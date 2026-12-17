import asyncio
import json

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from backend import groq, llm, store
from backend.config import ADVANCED, FAST, Problem, settings
from backend.main import app


@pytest.fixture
def remote(local, monkeypatch):
    monkeypatch.setattr(settings, "provider", "groq")
    monkeypatch.setattr(settings, "groq_key", SecretStr("test-only"))
    monkeypatch.setattr(groq, "usage", {FAST: groq.Usage(), ADVANCED: groq.Usage()})
    return llm.Preferences(provider="groq", model=FAST, groq_consent=True)


def mock_client(monkeypatch, handle):
    class MockClient(httpx.AsyncClient):
        def __init__(self, **kw):
            super().__init__(transport=httpx.MockTransport(handle), **kw)

    monkeypatch.setattr(httpx, "AsyncClient", MockClient)


def response(finish="stop"):
    data = {
        "id": "1",
        "object": "chat.completion.chunk",
        "created": 1,
        "model": FAST,
        "choices": [
            {
                "index": 0,
                "delta": {"content": "hello", "reasoning": "hidden"},
                "finish_reason": finish,
            }
        ],
        "x_groq": {"usage": {"total_tokens": 42}},
    }
    return httpx.Response(
        200,
        text="data: " + json.dumps(data) + "\n\ndata: [DONE]\n\n",
        headers={
            "content-type": "text/event-stream",
            "x-ratelimit-remaining-requests": "34",
        },
    )


async def collect(p):
    return "".join(
        [s async for s in llm.stream_text(p, [{"role": "user", "content": "test"}])]
    )


def test_groq_chat(remote, monkeypatch):
    calls = []

    def handle(r):
        assert str(r.url) == "https://api.groq.com/openai/v1/chat/completions"
        body = json.loads(r.content)
        assert body["stream"] and body["reasoning_effort"] == "low"
        assert body["include_reasoning"] is False and "tools" not in body
        assert body["max_completion_tokens"] == settings.groq_fast_output
        calls.append(body)
        return response()

    with TestClient(app) as c:
        assert c.get("/api/settings").json()["model"] == FAST
        assert c.put("/api/settings", json={"theme": "dark"}).status_code == 409
        path = "/api/chat/" + c.post("/api/chat", json={"name": "test"}).json()["id"]
        data = {
            "question": "hello",
            "provider": "groq",
            "model": FAST,
            "request": "abcdefgh",
        }
        assert c.post(path + "/stream", json=data).status_code == 403
        assert c.put(
            "/api/settings", json={**remote.model_dump(), "mcp": True, "tools": True}
        ).is_success
        assert (
            c.post(path + "/stream", json={**data, "model": ADVANCED}).status_code
            == 409
        )
        mock_client(monkeypatch, handle)
        monkeypatch.setattr(
            "backend.bridge.discover", lambda *a: pytest.fail("MCP discovery")
        )
        r = c.post(path + "/stream", json=data)
        assert '"done"' in r.text and "hidden" not in r.text
        assert c.get(path).json()[0]["answer"] == "hello"
        assert len(calls) == 1
        meter = c.get("/api/usage").json()[FAST]
        assert (
            meter["reported_tokens"] == 42 and meter["last_remaining"]["requests"] == 34
        )
        assert "test-only" not in r.text + c.get("/api/settings").text
        assert c.put("/api/settings", json={"provider": "local"}).is_success
        assert not c.get("/api/settings").json()["groq_consent"]
        assert store.prefs("local").model == settings.chat


@pytest.mark.parametrize(
    "status", [401, 403, 404, 429, 500, 504, "timeout", "partial", "length", "empty"]
)
def test_errors(remote, monkeypatch, status):
    calls = []

    def handle(r):
        calls.append(r)
        if status == "timeout":
            raise httpx.ReadTimeout("private")
        if status == "partial":
            return response(None)
        if status == "length":
            return response("length")
        if status == "empty":
            return httpx.Response(
                200,
                text="data: [DONE]\n\n",
                headers={"content-type": "text/event-stream"},
            )
        return httpx.Response(
            status,
            json={"error": {"message": "private"}},
            headers={"retry-after": "37"},
        )

    mock_client(monkeypatch, handle)
    with pytest.raises(Problem) as caught:
        asyncio.run(collect(remote))
    assert "private" not in str(caught.value)
    if status == 404:
        assert "model unavailable" in str(caught.value)
    if status == 504:
        assert "timed out" in str(caught.value)
    if status == 429:
        assert "37 seconds" in str(caught.value)
        with pytest.raises(Problem, match="rate limit"):
            asyncio.run(collect(remote))
    assert len(calls) == 1


def test_local_cap_and_embeddings(remote, monkeypatch):
    monkeypatch.setattr(settings, "groq_rpm", 1)

    def handle(r):
        if r.url.path.endswith("embeddings"):
            assert r.url.host == httpx.URL(settings.local_url).host
            assert r.headers["authorization"] == "Bearer ollama"
            return httpx.Response(
                200,
                json={
                    "data": [
                        {"embedding": [1.0, 0.0], "index": 0, "object": "embedding"}
                    ],
                    "model": "test",
                    "object": "list",
                    "usage": {"total_tokens": 1, "prompt_tokens": 1},
                },
            )
        return response()

    mock_client(monkeypatch, handle)
    assert asyncio.run(collect(remote)) == "hello"
    with pytest.raises(Problem, match="Local Groq"):
        asyncio.run(collect(remote))
    from backend.rag import embed

    assert asyncio.run(embed(remote, ["synthetic"])) == [[1.0, 0.0]]


def test_structured(remote, monkeypatch):
    from backend.rag import Evidence

    def handle(r):
        body = json.loads(r.content)
        assert body["response_format"] == {"type": "json_object"} and not body["stream"]
        assert body["reasoning_effort"] == "medium"
        assert body["max_completion_tokens"] == settings.groq_output
        return httpx.Response(
            200,
            json={
                "id": "1",
                "created": 1,
                "model": ADVANCED,
                "object": "chat.completion",
                "choices": [
                    {
                        "index": 0,
                        "message": {"content": '{"lines":[1]}', "role": "assistant"},
                        "finish_reason": "stop",
                    }
                ],
            },
        )

    remote.model = ADVANCED
    mock_client(monkeypatch, handle)
    assert asyncio.run(llm.generate(remote, "pick", "item", Evidence)).lines == [1]
    monkeypatch.setattr(settings, "groq_key", None)
    with pytest.raises(Problem, match="GROQ_API_KEY"):
        asyncio.run(collect(remote))


def test_cancel_and_close(remote, monkeypatch):
    started = asyncio.Event()
    closed = asyncio.Event()

    class Stalled(httpx.AsyncByteStream):
        async def __aiter__(self):
            started.set()
            await asyncio.Event().wait()
            yield b""

        async def aclose(self):
            closed.set()

    mock_client(
        monkeypatch,
        lambda r: httpx.Response(
            200, stream=Stalled(), headers={"content-type": "text/event-stream"}
        ),
    )

    async def run():
        task = asyncio.create_task(collect(remote))
        await asyncio.wait_for(started.wait(), 3)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(run())
    assert closed.is_set() and groq.usage[FAST].attempts == 1


def test_structured_consent_and_validation(remote, monkeypatch):
    from backend.rag import Evidence

    def handle(r):
        return httpx.Response(
            200,
            json={
                "id": "1",
                "created": 1,
                "model": FAST,
                "object": "chat.completion",
                "choices": [
                    {
                        "index": 0,
                        "message": {"content": "{}", "role": "assistant"},
                        "finish_reason": "stop",
                    }
                ],
            },
        )

    mock_client(monkeypatch, handle)
    remote.groq_consent = False
    with pytest.raises(Problem, match="Acknowledge"):
        asyncio.run(llm.generate(remote, "select", "private", Evidence))
    assert groq.usage[FAST].attempts == 0
    remote.groq_consent = True
    with pytest.raises(Problem, match="Invalid structured"):
        asyncio.run(llm.generate(remote, "select", "synthetic", Evidence))
    assert groq.usage[FAST].attempts == 1


def test_account_usage_hidden(remote, monkeypatch):
    monkeypatch.setattr(settings, "auth", True)
    with TestClient(app) as c:
        assert c.get("/api/usage").status_code == 401


def test_partial_answer_and_manual_recovery(remote, monkeypatch):
    calls = []
    remote.model = ADVANCED

    def handle(r):
        body = json.loads(r.content)
        calls.append(body)
        assert body["reasoning_effort"] == "medium"
        assert body["max_completion_tokens"] == settings.groq_advanced_output
        if len(calls) > 1:
            return response()
        first = {
            "choices": [
                {"index": 0, "delta": {"content": "a" * 7000}, "finish_reason": None}
            ]
        }
        last = {
            "choices": [
                {
                    "index": 0,
                    "delta": {"content": "final fragment"},
                    "finish_reason": "length",
                }
            ]
        }
        usage = {
            "choices": [],
            "x_groq": {
                "usage": {
                    "total_tokens": 4200,
                    "completion_tokens": 4096,
                    "completion_tokens_details": {"reasoning_tokens": 315},
                }
            },
        }
        body = "".join(
            "data: " + json.dumps(item) + "\n\n" for item in [first, last, usage]
        )
        return httpx.Response(
            200,
            text=body + "data: [DONE]\n\n",
            headers={"content-type": "text/event-stream"},
        )

    with TestClient(app) as c:
        c.put("/api/settings", json=remote.model_dump()).raise_for_status()
        path = "/api/chat/" + c.post("/api/chat", json={"name": "limit"}).json()["id"]
        data = {
            "question": "Explain a design",
            "request": "abcd1234",
            "model": ADVANCED,
            "provider": "groq",
        }
        mock_client(monkeypatch, handle)
        result = c.post(path + "/stream", json=data)
        assert (
            '"incomplete"' in result.text
            and '"done"' in result.text
            and '"error"' not in result.text
        )
        assert len(calls) == 1 and groq.usage[ADVANCED].tokens == 4200
        (partial,) = c.get(path).json()
        assert (
            partial["finish_reason"] == "length"
            and partial["completion_tokens"] == 4096
        )
        assert (
            partial["reasoning_tokens"] == 315
            and partial["answer"] == "a" * 7000 + "final fragment"
        )
        retry = {**data, "request": "abcd5678", "question": "Continue"}
        assert '"done"' in c.post(path + "/stream", json=retry).text
        assert calls[1]["messages"][-2]["content"].endswith("final fragment")
        assert len(calls[1]["messages"][-2]["content"]) < 7000
        assert (
            '"done"'
            in c.post(
                path + "/stream",
                json={**retry, "request": "replaced1", "regenerate": True},
            ).text
        )
        history = c.get(path).json()
        assert len(calls) == 3 and len(history) == 2
        assert (
            history[0] == partial
            and history[-1]["request"] == "replaced1"
            and history[-1]["finish_reason"] == "stop"
        )


@pytest.mark.parametrize(
    "kind", ["missing", "no_text", "network", "timeout", "filtered"]
)
def test_no_false_completion(remote, monkeypatch, kind):
    def handle(request):
        if kind == "network":
            raise httpx.ConnectError("secret")
        if kind == "timeout":
            raise httpx.ReadTimeout("secret")
        if kind == "no_text":
            return httpx.Response(
                200,
                headers={"content-type": "text/event-stream"},
                text='data: {"choices":[{"index":0,"delta":{},"finish_reason":"length"}]}\n\ndata: [DONE]\n\n',
            )
        return response(None if kind == "missing" else "content_filter")

    expected = {
        "missing": "interrupted",
        "no_text": "before returning",
        "network": "connection failed",
        "timeout": "timed out",
        "filtered": "unexpectedly",
    }
    with TestClient(app) as c:
        c.put("/api/settings", json=remote.model_dump()).raise_for_status()
        path = "/api/chat/" + c.post("/api/chat", json={"name": "partial"}).json()["id"]
        mock_client(monkeypatch, handle)
        result = c.post(
            path + "/stream",
            json={
                "question": "test",
                "request": "abcd1234",
                "model": FAST,
                "provider": "groq",
            },
        )
        assert (
            expected[kind] in result.text
            and '"done"' not in result.text
            and "secret" not in result.text
        )
        assert c.get(path).json() == []
        assert groq.usage[FAST].attempts == 1
