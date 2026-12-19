"""Run a bounded opt-in sample against the real Studio generation path."""

import argparse
import asyncio
import json
import tempfile
from pathlib import Path

from backend import llm, store, studio
from backend.config import ADVANCED, FAST, settings

cases = {
    r["id"]: r
    for name in ("studio-v1", "studio-v2", "studio-challenge")
    for r in json.loads(Path(f"evaluation/{name}.json").read_text(encoding="utf8"))
}
unseen = {
    r["id"]: r
    for r in json.loads(
        Path("evaluation/studio-unseen431.json").read_text(encoding="utf8")
    )
}
models = {"fast": FAST, "advanced": ADVANCED, "local": settings.chat}


async def sample(name, ids):
    provider = "local" if name == "local" else "groq"
    model = models[name]
    with tempfile.TemporaryDirectory() as root:
        settings.data = Path(root)
        store.init()
        store.prefs(
            "local",
            llm.Preferences(
                provider=provider, model=model, groq_consent=provider == "groq"
            ),
        )
        for cid in ids:
            case = (cases | unseen)[cid]
            setup = dict(
                model=model,
                provider=provider,
                kind="Technical",
                role="Developer",
                resume="",
                job=None,
                count=5,
                level=case["level"],
                mode="Practice",
            )
            if "profile" in case:
                profile = store.create("local", "resume", "Synthetic", case["profile"])
                setup.update(
                    kind="Resume",
                    resume=profile["id"],
                    profile_revision=profile["updated"],
                )
            slot = dict(topic="Technical", level=case["level"], rubric="Technical")
            body = dict(
                version=2,
                setup=setup,
                status="active",
                level=case["level"],
                metrics=[],
                current=dict(
                    **slot,
                    question=case["question"],
                    answer=case["answer"],
                    concepts=case["concepts"],
                ),
                plan=[slot.copy() for _ in range(5)],
                rounds=[
                    dict(question=f"Previous item {n}", score=None, skipped=True)
                    for n in range(4)
                ],
            )
            item = store.create("local", "interview", cid, body)
            result = (await studio.advance("local", item))["body"]
            turn = result["rounds"][-1]
            print(
                json.dumps(
                    dict(
                        case=cid,
                        model=model,
                        metrics=result["metrics"],
                        error=result.get("error"),
                        result={
                            k: turn.get(k)
                            for k in (
                                "score",
                                "criteria",
                                "observations",
                                "disposition",
                                "incorrect",
                                "correct",
                                "missing",
                                "reference",
                                "review",
                            )
                        },
                    )
                ),
                flush=True,
            )
            if result["metrics"][-1].get("error") in (429, 403, 503, 504):
                break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Groq sends only synthetic cases to the selected hosted model. Up to two calls per case."
    )
    parser.add_argument("--live", required=True, choices=models)
    parser.add_argument("ids", nargs="+", choices=cases | unseen)
    args = parser.parse_args()
    if len(args.ids) > 6:
        parser.error("Choose at most six cases per run.")
    asyncio.run(sample(args.live, args.ids))
