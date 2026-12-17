import pytest
from fastapi.testclient import TestClient

from backend import interview as m
from backend.main import app


def test_scores():
    assert m.weighted([100, 60, 50, 20]) == 68
    with pytest.raises(m.Problem):
        m.weighted([101] * 4)


def test_studio(local, monkeypatch):
    questions = iter(["Explain SQL indexes?", "How about storage cost?"])

    async def fake(p, prompt, data, schema):
        if schema == m.Profile:
            return schema(skills=["Python", "Invented"])
        if schema == m.Question:
            return schema(topic="DB", question=next(questions))
        if schema == m.Hint:
            return schema(hint="Consider sorting")
        return schema(
            scores=[100] * 4,
            feedback="clear",
            review="Practice",
            reference="Example",
            followup=True,
        )

    monkeypatch.setattr(m.llm, "generate", fake)
    with TestClient(app) as c:
        resume = c.post("/api/resumes", files={"file": ("r.txt", b"Python")}).json()
        assert resume["body"]["skills"] == ["Python"]
        item = c.post(
            "/api/interviews",
            json={
                "role": "Dev",
                "kind": "Resume",
                "level": "Intermediate",
                "count": 2,
                "resume": resume["id"],
                "immediate": False,
            },
        ).json()
        url = "/api/interviews/" + item["id"]
        for op in ["hint", "pause", "resume", "answer", "skip"]:
            old = item["updated"]
            item = c.post(
                url, json={"action": op, "answer": "index", "revision": old}
            ).json()
            if op == "answer":
                assert item["body"]["level"] == "Advanced"
                assert "reference" not in item["body"]["rounds"][0]
                assert (
                    c.post(url, json={"action": "skip", "revision": old}).status_code
                    == 409
                )
        assert item["body"]["report"]["overall"] == 50
        assert c.get(url + "/report").json()["topics"]["DB"] == 50
        stats = c.get("/api/performance").json()
        assert stats["misses"] == {"DB": 1}
        assert stats["trend"][0]["score"] == 50 and stats["completed"] == 1


def test_resume_deletion(local):
    with TestClient(app) as c:
        resume = m.store.create(local, "resume", "profile", {"skills": ["Python"]})
        session = m.store.create(
            local,
            "interview",
            "practice",
            {
                "status": "paused",
                "setup": {"resume": resume["id"], "immediate": True},
                "rounds": [],
            },
        )
        assert c.delete("/api/items/resume/" + resume["id"]).is_success
        updated = m.store.get(local, "interview", session["id"])
        assert not updated["body"]["setup"]["resume"]
        assert updated["updated"] != session["updated"]
        assert (
            c.post(
                "/api/interviews/" + session["id"],
                json={"action": "resume", "revision": updated["updated"]},
            ).json()["body"]["status"]
            == "active"
        )
