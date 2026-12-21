"""Frozen development/holdout annotations and bounded isolated Studio probes."""

import argparse
import asyncio
import json
import tempfile
import time
from pathlib import Path

from backend import bank, checks, core_review, llm, store, structured, studio
from backend.config import settings
from backend.rubric import Setup, plan
from scripts.studio_probe import cases, models, unseen

questions = {q.id: q for q in bank.active()}
fixtures = {
    c["id"]: c
    for name in ("fixture", "hold")
    for c in json.loads(
        Path(f"evaluation/structured-{name}.json").read_text(encoding="utf8")
    )
}
legacy = cases | unseen
matrix = {
    "fast": [
        "B27",
        "B28",
        "B29",
        "B30",
        "B31",
        "B32",
        "B02",
        "B03",
        "B04",
        "B05",
        "B01",
        "B19",
        "B10",
        "SECURITY-05",
        "H01",
        "H02",
        "H03",
        "H04",
    ],
    "advanced": ["B27", "B03", "B10", "project"],
    "local": ["B01", "B33"],
}
limits = {"fast": 28, "advanced": 8, "local": 4}


def answer(c):
    a = c["answer"]
    return legacy[a[1:]]["answer"] if a.startswith("@") else a


def oracle(c):
    q = questions[c["question"]]
    assert (q.version, q.rubric_version) == (c["version"], c["rubric_version"])
    a = checks.isolate(answer(c))
    spans = core_review.sources(a)
    schema, payload = structured.prepare(q, a, spans)
    rows = {}
    for key, mark in c["findings"].items():
        rows[key] = {"?": "unsure", "D": "absent", "-": "absent"}.get(mark) or {
            "Y": "yes",
            "X": "wrong",
            "P": "part",
        }[mark[0]] + ":E" + mark[1:]
    positive = next(
        (v.split(":")[1] for v in rows.values() if v.startswith(("yes", "part"))), "E1"
    )
    grade = (
        (
            "part"
            if c["kind"] in ("partial", "error") or "-" in c["findings"].values()
            else "yes"
        )
        + ":"
        + positive
    )
    rows.update(why=grade, clear="yes:" + positive, detail=grade)
    schema.model_validate(rows)
    result = structured.assess(q, spans, rows, payload["trace"], True)
    actual = {o["concept"]: o["verdict"] for o in result["observations"]}
    expected = {
        k: structured.VERDICT[v.split(":")[0]]
        for k, v in rows.items()
        if k not in structured.QUALITY and c["findings"][k] != "D"
    }
    assert actual == expected, (actual, expected)
    score = result["score"]
    assert (
        score is None
        if c["band"] is None
        else score is not None and c["band"][0] <= score <= c["band"][1]
    ), score
    return score


def confirmation():
    used = 0
    ids = ["B30", "B32"]
    for provider, planned in matrix.items():
        path = Path(".local") / f"stage432-{provider}.jsonl"
        rows = [
            json.loads(line) for line in path.read_text(encoding="utf8").splitlines()
        ]
        if [r["case"] for r in rows] != planned:
            raise ValueError("Original matrix incomplete")
        for row in rows:
            used += len(row["metric"]["attempts"])
            if provider == "fast" and row["case"] in ids and row["score"] is not None:
                raise ValueError("Already scored")
    if used + 2 * len(ids) > 40:
        raise ValueError("Insufficient slots")
    return ids


async def run(name, confirm=False, formative=False, restore=False):
    if restore and (name != "fast" or confirm or formative):
        raise ValueError("Restoration smoke test uses Fast only")
    if formative and (name != "fast" or confirm):
        raise ValueError("Formative verification uses Fast only")
    if confirm and name != "fast":
        raise ValueError("Only Fast graph and slice are eligible")
    cases_to_run = confirmation() if confirm else matrix[name]
    provider = "local" if name == "local" else "groq"
    model = models[name]
    path = Path(".local") / (
        "stage432-confirm.jsonl" if confirm else f"stage432-{name}.jsonl"
    )
    budget = limits[name]
    if restore:
        path = Path(".local/stage45-fast.jsonl")
        budget = 10
        cases_to_run = ["B03", "B19", "B27", "SECURITY-01", "B10", "project"]
    if formative:
        path = Path(".local/stage433-fast.jsonl")
        budget = 10
        cases_to_run = ["B27", "B02", "B32", "B10", "aggregate-new", "project"]
    with (
        tempfile.TemporaryDirectory() as folder,
        path.open("x", encoding="utf8") as log,
    ):
        settings.data = Path(folder)
        store.init()
        store.prefs(
            "local",
            llm.Preferences(
                provider=provider, model=model, groq_consent=name != "local"
            ),
        )
        used = 0
        for index, cid in enumerate(cases_to_run):
            if used + 2 > budget:
                print("Reserved ceiling reached", name, cid)
                break
            if restore and cid == "SECURITY-01":
                q = questions["fifo"]
                c = legacy[cid]
            elif cid == "aggregate-new":
                q = questions["aggregate"]
                c = {
                    "answer": "Remove rows with WHERE before grouping and use HAVING to reject whole groups. In a group of three rows with one missing price, COUNT(*) is three and COUNT(price) is two because it skips NULLs."
                }
            else:
                c = fixtures.get(cid) or legacy[cid]
                q = questions[c["question"]] if cid in fixtures else None
            args = dict(
                role="Developer",
                provider=provider,
                model=model,
                assessment="structured" if q else "exploratory",
                level=q.level if q else c["level"],
                count=1 if q else 5,
                topics=[bank.SUBJECTS[q.subject] if q else "Machine Learning"],
                kind="Technical",
                mode="Practice",
                request=f"synthetic-{index}",
            )
            if "profile" in c:
                profile = store.create("local", "resume", "Synthetic", c["profile"])
                args.update(
                    kind="Resume",
                    resume=profile["id"],
                    profile_revision=profile["updated"],
                )
            setup = Setup(**args)
            slots = plan(setup)
            b = dict(
                version=2,
                setup=setup.model_dump(),
                status="active",
                level=setup.level,
                metrics=[],
                rounds=[],
                plan=slots,
                current=None,
            )
            if q:
                b["bank"] = [q.model_dump()]
                bank.select(b)
            else:
                b["rounds"] = [
                    dict(score=None, skipped=True, question=f"Earlier question {i}")
                    for i in range(4)
                ]
                b["current"] = dict(
                    **slots[-1], question=c["question"], concepts=c["concepts"]
                )
            item = store.create("local", "interview", cid, b)
            start = time.monotonic()
            body = (
                await studio.act(
                    "local",
                    item["id"],
                    studio.Action(
                        action="answer", answer=answer(c), revision=item["updated"]
                    ),
                )
            )["body"]
            m = body["metrics"][-1]
            used += len(m.get("attempts", []))
            t = body["rounds"][-1] if body["status"] == "complete" else {}
            row = dict(
                case=cid,
                model=model,
                metric=m,
                score=t.get("score"),
                status=t.get("grading_status"),
                observations=t.get("observations", []),
                criteria=t.get("criteria"),
                disputed=t.get("disputed"),
                reference=t.get("reference"),
                error=body.get("error"),
            )
            if formative or restore:
                row.update(
                    uncertainty=t.get("uncertainty"),
                    review=t.get("review"),
                    overall=body.get("report", {}).get("overall"),
                    filtered=t.get("control_filtered"),
                )
            print(json.dumps(row), file=log, flush=True)
            print(
                name, cid, used, row["score"], row["status"], row["error"], flush=True
            )
            if m.get("error") in (401, 403, 429, 503, 504):
                break
            if provider == "groq" and index + 1 < len(cases_to_run):
                await asyncio.sleep(max(0, 23 - (time.monotonic() - start)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", choices=models)
    parser.add_argument("--confirm", action="store_true")
    parser.add_argument("--formative", action="store_true")
    parser.add_argument("--restore", action="store_true")
    args = parser.parse_args()
    if args.live:
        asyncio.run(run(args.live, args.confirm, args.formative, args.restore))
    else:
        for prefix in ("B", "H"):
            passed = 0
            for cid, c in fixtures.items():
                if cid.startswith(prefix):
                    try:
                        oracle(c)
                    except Exception as e:
                        print(cid, type(e).__name__, str(e))
                    else:
                        passed += 1
            print(prefix, passed)
