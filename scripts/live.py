import asyncio
import time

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


if __name__ == "__main__":
    asyncio.run(smoke())
