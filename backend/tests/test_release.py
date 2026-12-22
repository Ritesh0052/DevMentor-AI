"""Exercise the installed storage engine across a real process boundary."""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend import store
from backend.main import app


def test_clean_start_and_reopen(tmp_path):
    program = """
import asyncio
import sys

from backend import rag, store
from backend.llm import Preferences

async def fake(p, texts, query=False):
    return [[0.5, 0.5] for _ in texts]

rag.embed = fake
store.init()
rag.recover()
p = Preferences()
if sys.argv[1] == "create":
    assert not store.listing("local", "doc")
    assert not rag.vectors(store.settings.data).list_collections()
    asyncio.run(rag.upload("local", "lesson.txt", b"Queues preserve order.", p))
else:
    doc, = store.listing("local", "doc")
    hits = asyncio.run(rag.search("local", [doc["id"]], "Queues", p))
    assert "preserve order" in hits[0]["text"]
    rag.remove(doc["body"]["collection"])
    assert not rag.vectors(store.settings.data).list_collections()
"""
    for phase in ("create", "reopen"):
        subprocess.run(
            [sys.executable, "-c", program, phase],
            env={
                **os.environ,
                "DM_DATA": str(tmp_path),
                "DM_PROVIDER": "local",
                "PYTHONPATH": str(Path(__file__).resolve().parents[2]),
            },
            cwd=tmp_path,
            timeout=90,
            check=True,
        )


@pytest.mark.parametrize("host", ["localhost", "127.0.0.1"])
def test_empty_local_install(local, host):
    with TestClient(app, base_url=f"http://{host}:8000") as client:
        for kind in ("chat", "doc", "resume", "interview"):
            assert client.get(f"/api/items/{kind}").json() == []
        assert (
            client.get("/api/health", headers={"host": "outside.invalid"}).status_code
            == 400
        )
        assert client.post("/api/chat", headers={"origin": "null"}).status_code == 403
        assert (store.settings.data / "mentor.sqlite").is_file()
