"""Opt-in public multi-file check. No downloaded files are executed."""

from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.config import settings
from backend.main import app


def run():
    settings.data = Path(".local") / uuid4().hex
    settings.auth = False
    settings.provider = "local"
    url = "https://github.com/octocat/Spoon-Knife"
    with TestClient(app) as client:
        client.put(
            "/api/settings", json={"mcp": True, "external": True}
        ).raise_for_status()
        repo = (
            client.post("/api/repository", json={"url": url}).raise_for_status().json()
        )
        paths = [p for p in repo["files"] if p.endswith((".html", ".css"))][:2]
        assert len(paths) == 2, repo["files"]
        query = {
            "url": url,
            "paths": paths,
            "commit": repo["commit"],
            "question": "What does this page contain, and what styling rules are present? Cite the HTML and CSS separately.",
        }
        response = client.post("/api/repository/analysis", json=query)
        if not response.is_success:
            print(response.json())
        result = response.raise_for_status().json()
        assert result["commit"] == repo["commit"]
        for note in result["findings"]:
            path = note["path"]
            assert path in paths
            src = (
                client.post(
                    "/api/repository",
                    json={"url": url, "commit": repo["commit"], "path": path},
                )
                .raise_for_status()
                .json()
            )
            assert note["excerpt"] in src["text"].replace("\r\n", "\n")
            print(path, note["start"], note["end"], note["explanation"][:240])
        assert {n["path"] for n in result["findings"]} == set(paths)


if __name__ == "__main__":
    run()
