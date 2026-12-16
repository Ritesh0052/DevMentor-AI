import asyncio

from backend.bridge import invoke
from backend.llm import Preferences


async def run():
    p = Preferences(mcp=True, external=True)
    args = {"url": "https://github.com/octocat/Hello-World"}
    data = await invoke("mcp_local_github", args, p)
    print(data)
    assert "README" in data["files"]
    file = await invoke(
        "mcp_local_github", {**args, "path": "README", "commit": data["commit"]}, p
    )
    assert file["text"].strip()
    print(len(file["text"]))


if __name__ == "__main__":
    asyncio.run(run())
