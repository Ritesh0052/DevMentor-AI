"""Opt-in synthetic integration run. Measure the actual API iterator before HTTP buffering."""

import argparse
import asyncio
import json
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from backend import api, groq, rag, store
from backend.config import ADVANCED, FAST, settings
from backend.llm import Preferences
from scripts.relay import CASES, FILES, ROOT, score


class Connected:
    async def is_disconnected(self):
        return False


async def run(numbers):
    settings.data = Path(".local") / uuid4().hex
    store.init()
    owner = "local"
    items = []
    print(settings.data, flush=True)
    async with rag.embedding_session():
        for name in FILES:
            items.append(
                await rag.upload(owner, name, (ROOT / name).read_bytes(), Preferences())
            )
        for i, number in enumerate(numbers):
            model = ADVANCED if i % 2 else FAST
            p = Preferences(provider="groq", groq_consent=True, model=model)
            store.prefs(owner, p)
            case = CASES[number - 1]
            ids = [items[j]["id"] for j in case["scope"]]
            q = api.Turn(
                question=case["q"],
                ids=ids,
                workflow="ask",
                provider="groq",
                model=model,
                request=uuid4().hex,
            )
            chat = store.create(owner, "chat", "Sample")
            before = groq.usage[model].attempts
            start = perf_counter()
            stream = await api.stream(owner, chat["id"], q, Connected())
            first = None
            async for line in stream.body_iterator:
                event = json.loads(line[6:])
                if event["type"] == "error":
                    raise RuntimeError(event["value"])
                if event["type"] == "token" and first is None:
                    first = perf_counter() - start
            elapsed = perf_counter() - start
            turn = store.history(owner, chat["id"])[0]
            hits = turn["sources"]
            for h in hits:
                assert h["doc"] in ids
                item = next(x for x in items if x["id"] == h["doc"])
                _, _, text = rag.manifest(item)[int(h["chunk"])]
                assert h["text"] in text and h["source_id"] == rag.source_id(
                    h["doc"], int(h["chunk"]), text
                )
            print(
                number,
                turn["retrieval_ms"],
                turn.get("prompt_ms"),
                round(first, 3),
                round(elapsed, 3),
                groq.usage[model].attempts - before,
                turn.get("prompt_tokens"),
                turn.get("completion_tokens"),
                turn["citation_failures"],
                len(hits),
                score(case, hits, items),
                repr(turn["answer"]),
                flush=True,
            )
            await asyncio.sleep(2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--remaining-missing",
        action="store_true",
        help="Only the four other abstention checks",
    )
    args = parser.parse_args()
    asyncio.run(
        run(
            [12, 24, 41, 46]
            if args.remaining_missing
            else [1, 16, 10, 13, 14, 23, 25, 42]
        )
    )
