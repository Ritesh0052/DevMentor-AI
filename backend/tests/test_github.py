import asyncio

import httpx
import pytest

from backend import github


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1/",
        "https://github.com.evil.com/x/y",
        "https://github.com/../x",
        "https://github.com/a/b?x",
        "file:///secret",
    ],
)
def test_url(url):
    with pytest.raises(ValueError):
        github.repo_name(url)


def test_files(monkeypatch):
    async def fake(api, url, params=None):
        if "contents" in url:
            return {"size": 3, "type": "file", "encoding": "base64", "content": "YWJj"}
        raise httpx.HTTPStatusError(
            "limited", request=httpx.Request("GET", url), response=httpx.Response(429)
        )

    monkeypatch.setattr(github, "fetch", fake)
    url = "https://github.com/example/repo"
    assert "429" in asyncio.run(github.repository(url))["error"]
    for path in ["../private.txt", "bad.exe"]:
        assert "error" in asyncio.run(github.repository(url, path, "a" * 40))
    assert asyncio.run(github.repository(url, "README.md", "a" * 40))["text"] == "abc"


def test_cross_file_review(local, monkeypatch):
    from backend import store
    from backend import workbench as w
    from backend.llm import Preferences, Problem

    calls = []

    async def fake(name, args, p):
        calls.append(args["path"])
        return {**args, "text": "first\nsecond"}

    async def generate(p, instruction, data, schema):
        assert "File 2: app.py" in data
        return schema(
            findings=[
                {"file": 2, "start": 2, "end": 2, "explanation": "valid"},
                {"file": 1, "start": 1, "end": 8, "explanation": "invalid"},
            ]
        )

    monkeypatch.setattr(w.bridge, "invoke", fake)
    monkeypatch.setattr(w.llm, "generate", generate)
    req = w.Overview(
        url="https://github.com/example/project",
        commit="c" * 40,
        paths=["README", "app.py"],
        question="How is the app organized?",
    )
    store.prefs(local, Preferences(external=True, mcp=True))
    for _ in range(2):
        rows = asyncio.run(w.overview(local, req))["findings"]
        assert (
            len(rows) == 1
            and rows[0]["path"] == "app.py"
            and rows[0]["excerpt"] == "second"
        )
    assert calls == req.paths
    store.prefs(local, Preferences())
    with pytest.raises(Problem):
        asyncio.run(w.overview(local, req))
