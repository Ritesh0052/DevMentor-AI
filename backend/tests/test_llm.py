import asyncio
import json
from types import SimpleNamespace

import httpx
import pytest

from backend import llm


def test_modes():
    assert (
        llm.options(llm.Preferences(), [{"role": "user"}])["messages"][-1]["content"]
        == "\n/no_think"
    )
    fast = llm.options(llm.Preferences(), [{"role": "user", "content": "Explain"}])
    assert fast["temperature"] == 0 and fast["reasoning_effort"] == "high"
    assert fast["messages"][0]["content"] == "Explain\n/no_think"
    assert "temperature" not in llm.options(llm.Preferences(deep=True), [])
    assert "reasoning_effort" not in llm.options(llm.Preferences(model="other"), [])
    with pytest.raises(llm.Problem):
        llm.options(llm.Preferences(deep=True, provider="hosted"), [])


def test_private_stream(monkeypatch):
    async def fake(*args):
        for part in [None, "one", "two"]:
            yield SimpleNamespace(content=part, reasoning="secret")

    monkeypatch.setattr(llm, "deltas", fake)

    async def run():
        return [x async for x in llm.stream_text(llm.Preferences(), [])]

    assert asyncio.run(run()) == ["one", "two"]


@pytest.mark.parametrize("status", ["ok", "truncated", "length", "bad", "cancel"])
def test_fast_text_stream(monkeypatch, status):
    text = 'Sample\n"quoted" \\ \U0001f609'
    encoded = json.dumps({"answer": text})

    def handle(request):
        body = json.loads(request.content)
        assert request.url.path == "/api/chat" and body["stream"] and not body["think"]
        events = [{"message": {"content": c, "thinking": "private"}} for c in encoded]
        if status == "bad":
            events.pop()
        if status != "truncated":
            events.append(
                {"message": {"content": ""}, "done": True, "done_reason": status}
            )
        return httpx.Response(200, text="\n".join(json.dumps(e) for e in events))

    client = httpx.AsyncClient(transport=httpx.MockTransport(handle))
    monkeypatch.setattr(llm.httpx, "AsyncClient", lambda **kw: client)

    async def run():
        stream = llm.fast_text(
            llm.Preferences(),
            [
                {"role": "system", "content": "tutor"},
                {"role": "user", "content": "hello"},
            ],
        )
        if status == "cancel":
            assert await anext(stream) == "S"
            await stream.aclose()
        else:
            parts = [part async for part in stream]
            assert len(parts) > 1 and "".join(parts) == text

    if status in ("ok", "cancel"):
        asyncio.run(run())
    else:
        with pytest.raises(llm.Problem):
            asyncio.run(run())
    assert client.is_closed and not llm.gate.locked()
