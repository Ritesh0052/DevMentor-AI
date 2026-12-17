"""Isolated local Relay retrieval benchmark. No generation calls."""

import asyncio
import json
import statistics
import time
from pathlib import Path
from uuid import uuid4

from backend import rag, store
from backend.config import settings
from backend.llm import Preferences

ROOT = Path("evaluation/relay")
FILES = ["operations.md", "engineering.md", "field.md"]
CASES = json.loads((ROOT / "questions.json").read_text(encoding="utf8"))


def score(case, hits, items):
    ranks = []
    for fact in case["expected"]:
        doc, label = fact.split(":", 1)
        ranks.append(
            next(
                (
                    i
                    for i, h in enumerate(hits, 1)
                    if h["doc"] == items[int(doc)]["id"] and label in h["text"]
                ),
                0,
            )
        )
    return ranks


async def bench():
    settings.data = Path(".local") / uuid4().hex
    store.init()
    p = Preferences(k=5)
    items = []
    print("data", settings.data, flush=True)
    for f in FILES:
        start = time.perf_counter()
        item = await rag.upload("local", f, (ROOT / f).read_bytes(), p)
        items.append(item)
        print(
            f, item["body"]["chunks"], round(time.perf_counter() - start, 3), flush=True
        )
    results = []
    for case in CASES:
        ids = [items[i]["id"] for i in case["scope"]]
        start = time.perf_counter()
        hits = await rag.search("local", ids, case["q"], p)
        elapsed = time.perf_counter() - start
        results.append(
            dict(
                id=case["id"],
                split=case["split"],
                ranks=score(case, hits, items),
                seconds=elapsed,
            )
        )
    (settings.data / "scores.json").write_text(json.dumps(results))
    for subset in ("dev", "held", "all"):
        rows = [r for r in results if r["split"] == subset or subset == "all"]
        ranks = [r["ranks"] for r in rows if r["ranks"]]
        print(
            subset,
            len(rows),
            len(ranks),
            "recall",
            statistics.mean(sum(bool(x) for x in a) / len(a) for a in ranks),
            "mrr",
            statistics.mean(max((1 / x if x else 0) for x in a) for a in ranks),
            "cold/median",
            rows[0]["seconds"],
            statistics.median(r["seconds"] for r in rows[1:]),
            "miss",
            [r["id"] for r in rows if 0 in r["ranks"]],
        )


if __name__ == "__main__":
    asyncio.run(bench())
