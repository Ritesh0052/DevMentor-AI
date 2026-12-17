from fastapi.testclient import TestClient

from backend import agent
from backend.main import app


def test_api(local, monkeypatch):
    async def fake(*args):
        yield "token", "Hello"
        yield "token", " world"

    monkeypatch.setattr(agent, "run", fake)
    with TestClient(app) as c:
        uid = c.post("/api/chat", json={"name": "first"}).json()["id"]
        url = "/api/chat/" + uid
        payload = {
            "question": "python",
            "model": "qwen3:4b",
            "deep": False,
            "provider": "local",
            "request": "abcd1234",
        }
        r = c.post(url + "/stream", json=payload)
        assert r.text.count('"token"') == 2 and '"done"' in r.text
        assert c.post(url + "/stream", json=payload).status_code == 409
        assert c.get(url).json()[0]["answer"] == "Hello world"
        assert c.patch(url, json={"name": "new"}).json()["name"] == "new"
        assert (
            c.post(url + "/stream", json={**payload, "question": " "}).status_code
            == 422
        )
        assert c.delete("/api/items/chat/" + uid).is_success
        assert c.get(url).status_code == 404
        assert (
            c.post("/api/chat", headers={"origin": "https://other.example"}).status_code
            == 403
        )


def test_mentor_bypasses_legacy_tools(local, monkeypatch):
    from backend import bridge, llm, rag

    calls = []

    async def answer(p, messages):
        calls.append(messages)
        yield "One reply"

    def unexpected(*args, **kwargs):
        raise AssertionError("Unexpected tool or retrieval")

    monkeypatch.setattr(llm, "fast_text", answer)
    monkeypatch.setattr(bridge, "discover", unexpected)
    monkeypatch.setattr(agent, "run", unexpected)
    monkeypatch.setattr(rag, "grounded", unexpected)
    with TestClient(app) as c:
        prefs = dict(provider="local", model="qwen3:4b", tools=True, mcp=True)
        assert c.put("/api/settings", json=prefs).is_success
        uid = c.post("/api/chat", json={"name": "practice"}).json()["id"]
        data = dict(
            provider="local",
            model=prefs["model"],
            question="Review my code",
            request="mentor-01",
            mentor=True,
        )
        result = c.post(f"/api/chat/{uid}/stream", json=data)
        assert '"done"' in result.text and len(calls) == 1
        assert calls[0][-1]["content"] == data["question"]
        arithmetic = {**data, "question": "12 * (9 - 2)", "request": "mentor-02"}
        assert '"done"' in c.post(f"/api/chat/{uid}/stream", json=arithmetic).text
        row = c.get(f"/api/chat/{uid}").json()[-1]
        assert row["model"] == "Local calculator" and row["answer"] == "84"
        arithmetic.update(question="1 / 0", request="mentor-03")
        assert '"error"' in c.post(f"/api/chat/{uid}/stream", json=arithmetic).text
        assert len(calls) == 1
