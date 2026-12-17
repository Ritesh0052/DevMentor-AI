import asyncio
import time

from backend import agent
from backend.llm import Preferences, stream_text
from backend.main import ready


async def smoke():
    print(await ready())
    for deep in (False, True):
        start = time.monotonic()
        parts = []
        async for text in stream_text(
            Preferences(deep=deep),
            [
                {
                    "role": "user",
                    "content": "Return only the number equal to two plus two.",
                }
            ],
        ):
            if not parts:
                print("first", time.monotonic() - start)
            parts.append(text)
        result = "".join(parts).strip()
        print(
            "deep",
            deep,
            "correct",
            result == "4",
            "length",
            len(result),
            "seconds",
            time.monotonic() - start,
        )
        assert result == "4"
    p = Preferences()
    if p.model.split(":")[0] == "qwen3":
        start = time.monotonic()
        parts = []
        messages = [
            {"role": "system", "content": "You are a programming tutor."},
            {
                "role": "user",
                "content": "Reply with only this exact phrase: A stack uses last in first out order.",
            },
        ]
        async for kind, value in agent.run("local", p, messages, []):
            assert kind == "token"
            if not parts:
                print("native first", time.monotonic() - start)
            parts.append(value)
        print("native chunks", len(parts), "seconds", time.monotonic() - start)
        assert (
            len(parts) > 1
            and "".join(parts).strip() == "A stack uses last in first out order."
        )


if __name__ == "__main__":
    asyncio.run(smoke())
