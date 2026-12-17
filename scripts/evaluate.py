import asyncio
import time
from pathlib import Path
from uuid import uuid4

from backend import rag, store
from backend.config import settings
from backend.llm import Preferences

cases = [
    ("How many sick leaves do I get?", "10 days"),
    ("How many earned leaves do I get?", "18 days"),
    ("How long before quitting must I inform the company?", "60 days"),
    ("How many maternity leaves do I get?", None),
    ("Does the company provide gym memberships?", None),
    ("Calculate food reimbursement for five days.", "4,000"),
    (
        "Calculate reimbursement for traveling 250 kilometers using a personal vehicle.",
        "2,500",
    ),
    ("Can I carry forward all 18 earned leaves?", "8 days"),
    ("Which database and how many days of casual leave?", "PostgreSQL|12 days"),
]


async def run():
    settings.data = Path(".local") / uuid4().hex
    store.init()
    p = Preferences()
    ids = []
    t = time.monotonic()
    for path in Path("sample_documents").iterdir():
        ids.append((await rag.upload("local", path.name, path.read_bytes(), p))["id"])
    print("index seconds", time.monotonic() - t, flush=True)
    passed = 0
    for q, label in cases:
        t = time.monotonic()
        hits = await rag.search("local", ids, q, p)
        assert hits
        elapsed = time.monotonic() - t
        observed = []
        answer, refs = await rag.grounded("local", ids, q, p, retrieved=observed)
        valid = all(
            any(
                r["doc"] == h["doc"]
                and r["chunk"] == h["chunk"]
                and r["text"] in h["text"]
                for h in observed
            )
            for r in refs
        )
        correct = (
            (bool(refs) and all(part in answer for part in label.split("|")))
            if label
            else (not refs and "sufficient evidence" in answer)
        )
        passed += int(correct and valid)
        print(q, answer, valid, len(refs), elapsed, flush=True)
    print(f"Label and excerpt checks: {passed}/{len(cases)}")
    if passed != len(cases):
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(run())
