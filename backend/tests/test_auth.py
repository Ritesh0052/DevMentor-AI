import secrets

from fastapi.testclient import TestClient

from backend import store
from backend.main import app


def test_isolation(local, monkeypatch):
    monkeypatch.setattr(store.settings, "auth", True)
    with TestClient(app) as a, TestClient(app) as b:
        assert a.get("/api/settings").status_code == 401
        for client, name in [(a, "alice"), (b, "bravo")]:
            data = {"username": name, "password": secrets.token_urlsafe()}
            r = client.post("/api/auth/register", json=data)
            assert r.is_success and "HttpOnly" in r.headers["set-cookie"]
        uid = a.post("/api/chat", json={"name": "private"}).json()["id"]
        assert b.get("/api/chat/" + uid).status_code == 404
        assert b.get("/api/items/chat").json() == []
        a.put("/api/settings", json={"style": "private profile"}).raise_for_status()
        assert b.get("/api/settings").json()["style"] == ""
        for kind in ["doc", "resume", "interview"]:
            item = store.create("alice", kind, "private")
            assert b.get("/api/items/" + kind).json() == []
            if kind == "doc":
                assert (
                    b.post(
                        "/api/search", json={"ids": [item["id"]], "question": "private"}
                    ).status_code
                    == 404
                )
                assert (
                    b.post("/api/documents/" + item["id"] + "/index").status_code == 404
                )
            if kind == "interview":
                assert (
                    b.get("/api/interviews/" + item["id"] + "/report").status_code
                    == 404
                )
            assert b.delete("/api/items/" + kind + "/" + item["id"]).status_code == 404
        assert b.post("/api/auth/logout").is_success
        assert b.get("/api/performance").status_code == 401
        assert b.post("/api/auth/login", json=data).is_success
        assert (
            b.post(
                "/api/auth/login", json={**data, "password": secrets.token_urlsafe()}
            ).status_code
            == 401
        )
