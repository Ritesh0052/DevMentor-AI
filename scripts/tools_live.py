"""Optional checks using public and synthetic inputs only."""

from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.config import settings
from backend.main import app


def run():
    settings.data = Path(".local") / uuid4().hex
    settings.auth = False
    settings.provider = "local"
    with TestClient(app) as c:
        c.put("/api/settings", json={"tools": True}).raise_for_status()
        uid = c.post("/api/chat", json={"name": "tool check"}).json()["id"]
        r = c.post(
            "/api/chat/" + uid + "/stream",
            json={
                "question": "Call the calculator tool with expression 231 * 17. Return only the result.",
                "request": uuid4().hex,
                "model": settings.chat,
                "provider": "local",
                "deep": False,
            },
        )
        print(
            "tool event",
            '"tool"' in r.text,
            "product",
            "3927" in r.text,
            "done",
            '"done"' in r.text,
            flush=True,
        )
        if '"error"' in r.text:
            print(r.text.split('"error"')[-1][:140])
        if '"done"' in r.text:
            turn = c.get("/api/chat/" + uid).json()[-1]
            call, result = turn["trace"]
            assert call["tool_calls"][0]["function"]["name"] == "calculator"
            assert result["tool_call_id"] == call["tool_calls"][0]["id"]
            assert result["content"] == "3927" and "3927" in turn["answer"]
        code = c.post(
            "/api/code",
            json={
                "language": "Python",
                "task": "Give only the time complexity in Big O.",
                "code": "def count(xs): return sum(x for x in xs)",
            },
        )
        print("code", code.status_code, "O(n)" in code.text, flush=True)
        c.put("/api/settings", json={"mcp": True, "external": True}).raise_for_status()
        file = c.post(
            "/api/repository",
            json={
                "url": "https://github.com/octocat/Hello-World",
                "path": "README",
                "commit": "7fd1a60b01f91b314f59955a4e4d4e80d8edf11d",
                "question": "What greeting appears in this README?",
            },
        )
        print(
            "repo",
            file.status_code,
            file.json().get("finding", file.json().get("detail")),
            flush=True,
        )
        assert '"tool"' in r.text and "3927" in r.text and '"done"' in r.text
        assert code.is_success and "O(n)" in code.text
        assert file.is_success and file.json()["finding"]["start"] == 1


if __name__ == "__main__":
    run()
