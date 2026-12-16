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
