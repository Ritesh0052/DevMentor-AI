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
