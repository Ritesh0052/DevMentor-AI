"""Isolated local Relay retrieval benchmark. No generation calls."""

import argparse
import asyncio
import json
import statistics
import time
from pathlib import Path
from uuid import uuid4

from backend import rag, ranking, store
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


async def bench(flat=False, codes=False):
    settings.data = Path(".local") / uuid4().hex
    store.init()
    p = Preferences(k=5)
    items = []
    print("data", settings.data, flush=True)
    files = FILES
    cases = CASES
    if codes:
        files = ["Diagnostics.md"]
        cases = [
            dict(
                id=i,
                split="dev",
                q=f"Which channel handles RX-{i:03}?",
                expected=[f"0:route {i + 230}"],
                scope=[0],
                prior="",
            )
            for i in range(1, 25)
        ]
    for f in files:
        start = time.perf_counter()
        data = (
            "\n".join(
                f"## Warning RX-{i:03}\nA connection warning goes to route {i + 230}."
                for i in range(1, 25)
            ).encode()
            if codes
            else (ROOT / f).read_bytes()
        )
        if flat:
            data = data.replace(b"## ", b"\n")
        item = await rag.upload("local", f, data, p)
        print({k: v for k, v in item["body"].items() if k.endswith("_ms")})
        items.append(item)
        print(
            f, item["body"]["chunks"], round(time.perf_counter() - start, 3), flush=True
        )
    results = {"semantic": [], "hybrid": []}
    for case in cases:
        if flat and case["split"] != "dev":
            continue
        ids = [items[i]["id"] for i in case["scope"]]
        start = time.perf_counter()
        q = ranking.contextual(case["q"], case["prior"])
        hits = await rag.candidates("local", ids, q, p)
        retrieval = time.perf_counter() - start
        for mode in results:
            t = time.perf_counter()
            ranked = ranking.rank(hits, q, 5, hybrid=mode == "hybrid")
            elapsed = retrieval + time.perf_counter() - t
            results[mode].append(
                dict(
                    id=case["id"],
                    split=case["split"],
                    ranks=score(case, ranked, items),
                    seconds=elapsed,
                    chars=sum(len(h["text"]) for h in ranked),
                )
            )
    (settings.data / "scores.json").write_text(json.dumps(results))
    for mode, rows in results.items():
        print(
            mode,
            "mean retrieved chars",
            round(statistics.mean(r["chars"] for r in rows)),
        )
        report(rows)


def report(results):
    for subset in ("dev", "held", "all"):
        rows = [r for r in results if r["split"] == subset or subset == "all"]
        if not rows:
            continue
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


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--flat", type=int, choices=[350, 950])
    parser.add_argument("--codes", action="store_true")
    args = parser.parse_args()
    if args.flat:
        settings.chunk = args.flat
    async with rag.embedding_session():
        await bench(bool(args.flat), args.codes)


if __name__ == "__main__":
    asyncio.run(main())
