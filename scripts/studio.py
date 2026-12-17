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
        resume = c.post(
            "/api/resumes",
            files={
                "file": ("student.md", Path("sample_resumes/student.md").read_bytes())
            },
        ).json()
        print(resume.get("body", resume), flush=True)
        assert "Python" in str(resume["body"])
        item = c.post(
            "/api/interviews",
            json={
                "role": "Python intern",
                "kind": "Resume",
                "level": "Beginner",
                "count": 1,
                "resume": resume["id"],
                "topics": "Python",
            },
        ).json()
        print(item, flush=True)
        url = "/api/interviews/" + item["id"]
        item = c.post(
            url,
            json={
                "action": "answer",
                "answer": "I used SQLite to persist study sessions with a table for start and end times and parameterized inserts.",
                "revision": item["updated"],
            },
        ).json()
        print(item, flush=True)
        assert 0 <= item["body"]["report"]["overall"] <= 100
    with TestClient(app) as c:
        assert c.get(url + "/report").json() == item["body"]["report"]


if __name__ == "__main__":
    run()
