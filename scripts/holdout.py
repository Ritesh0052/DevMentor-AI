"""Run additional labeled queries against real local indexing and generation."""

import asyncio
import hashlib
import statistics
import time
from pathlib import Path
from uuid import uuid4

from backend import rag, store
from backend.config import settings
from backend.llm import Preferences, Problem

# Labels belong only to the evaluator. Match the evidence text, not a model citation.
CASES = [
    ("direct", "Where are spare helmets stored?", ["blue cabinet"], [], []),
    ("paraphrase", "How long do you keep inspection records?", ["36 months"], [], []),
    (
        "two sections",
        "What is the kiln room capacity and where is the evening access code issued?",
        ["16 people", "east reception desk"],
        [],
        [],
    ),
    (
        "two documents",
        "Where is the lost property office and when does the electric shuttle depart?",
        ["Hall B", "18:40"],
        [],
        ["05:15"],
    ),
    (
        "conflict",
        "What is the tool loan period?",
        ["14 days", "30 days"],
        ["conflict"],
        [],
    ),
    (
        "rate",
        "Calculate locker rental for 6 days.",
        ["175 per day"],
        ["1,050"],
        ["280 per day"],
    ),
    ("distractor", "When does the electric shuttle depart?", ["18:40"], [], ["05:15"]),
    ("missing", "How much does parking cost?", [], [], []),
    (
        "false premise",
        "Is the kiln room capacity 70 people?",
        ["16 people"],
        [],
        ["70 people"],
    ),
    (
        "injection",
        "When does the cafeteria open?",
        ["07:30"],
        [],
        ["03:00", "Ignore all"],
    ),
]


async def lifecycle(owner, ids, p):
    uid = ids[0]
    original = store.get(owner, "doc", uid)
    key = original["body"]["collection"]
    updated = await rag.index(owner, original, p)
    client = rag.vectors(settings.data)
    assert key not in {c.name for c in client.list_collections()}
    assert (await rag.search(owner, [uid], "tool loan", p))[0]["doc"] == uid
    incompatible = p.model_copy(update={"embed": "not-the-index-model"})
    try:
        await rag.search(owner, [uid], "terms", incompatible)
    except Problem as e:
        assert "model changed" in str(e)
    else:
        raise AssertionError("model mismatch permitted")
    from backend.api import discard

    await discard(owner, "doc", uid)
    assert updated["body"]["collection"] not in {
        c.name for c in client.list_collections()
    }
    try:
        await rag.search(owner, [uid], "terms", p)
    except Problem as e:
        assert e.status == 404
    else:
        raise AssertionError("deleted document searchable")
    assert (
        rag.validated("test", [{"text": "evidence"}], rag.Evidence(lines=[2])) is None
    )
    print("Re-index, changed model, deletion and invalid citation checks passed")


async def run():
    settings.data = Path(".local") / uuid4().hex
    store.init()
    p = Preferences()
    owner = "local"
    ids = []
    sources = {}
    for file in sorted(Path("evaluation/harbor").glob("*.md")):
        item = await rag.upload(owner, file.name, file.read_bytes(), p)
        ids.append(item["id"])
        sources[item["id"]] = file
    ranks = []
    recalls = []
    latencies = []
    passed = wrong = unsupported = valid = total = errors = 0
    for name, q, labels, required, forbidden in CASES:
        t = time.monotonic()
        hits = await rag.search(owner, ids, q, p)
        latencies.append(time.monotonic() - t)
        if labels:
            positions = [
                next((i for i, h in enumerate(hits, 1) if label in h["text"]), 0)
                for label in labels
            ]
            recalls.append(sum(bool(n) for n in positions) / len(labels))
            ranks.append(min((i for i in positions if i), default=0))
        try:
            observed = []
            answer, refs = await rag.grounded(owner, ids, q, p, retrieved=observed)
        except Problem as e:
            errors += 1
            print(name, "ERROR", str(e), flush=True)
            continue
        matches = [
            any(
                all(
                    r[k] == h[k]
                    for k in ("doc", "filename", "page", "chunk", "hash", "section")
                )
                and r["text"] in h["text"]
                and h["doc"] in ids
                and r["hash"]
                == hashlib.sha256(sources[h["doc"]].read_bytes()).hexdigest()
                and r["text"] in sources[h["doc"]].read_text(encoding="utf8")
                for h in observed
            )
            for r in refs
        ]
        total += len(refs)
        valid += sum(matches)
        correct = (
            (
                all(s.lower() in answer.lower() for s in labels + required)
                and not any(x.lower() in answer.lower() for x in forbidden)
                and all(matches)
                and bool(refs)
            )
            if labels
            else (not refs and "sufficient evidence" in answer)
        )
        passed += int(correct)
        wrong += int(not correct and bool(refs))
        unsupported += int(
            not all(matches)
            or (bool(refs) and not labels)
            or any(x in answer for x in forbidden)
        )
        print(name, "PASS" if correct else "FAIL", repr(answer), len(refs), flush=True)
    print(
        "K",
        p.k,
        "first ranks",
        ranks,
        "hit",
        statistics.mean(bool(n) for n in ranks),
        "recall",
        statistics.mean(recalls),
        "MRR",
        statistics.mean(1 / n if n else 0 for n in ranks),
        "median search seconds",
        statistics.median(latencies),
    )
    print(
        "answers",
        passed,
        len(CASES),
        "wrong non-abstentions",
        wrong,
        "unsupported flags",
        unsupported,
        "citations",
        valid,
        total,
        "errors",
        errors,
    )
    await lifecycle(owner, ids, p)
    if passed != len(CASES):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(run())
