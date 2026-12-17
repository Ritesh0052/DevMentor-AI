"""Opt-in synthetic streaming benchmark against a disposable loopback server."""

import argparse
import json
import socket
import statistics
import threading
import time
from pathlib import Path
from uuid import uuid4

import httpx
import uvicorn

from backend.config import ADVANCED, FAST, settings
from backend.main import app


def measure(client, model, repeats):
    remote = model in (FAST, ADVANCED)
    prefs = {
        "provider": "groq" if remote else "local",
        "model": model,
        "groq_consent": remote,
    }
    client.put("/api/settings", json=prefs).raise_for_status()
    question = "In one sentence, what is binary search's worst-case time complexity and what must be true of the input?"
    samples = []
    for _ in range(repeats):
        path = (
            "/api/chat/"
            + client.post("/api/chat", json={"name": "Synthetic"}).json()["id"]
        )
        data = {
            "provider": prefs["provider"],
            "model": model,
            "deep": False,
            "question": question,
            "request": uuid4().hex,
        }
        answer = ""
        first = None
        done = False
        start = time.perf_counter()
        with client.stream("POST", path + "/stream", json=data) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line.startswith("data: "):
                    continue
                event = json.loads(line[6:])
                if event["type"] == "error":
                    raise RuntimeError(event["value"])
                if event["type"] == "token":
                    answer += event["value"]
                    if first is None and answer.strip():
                        first = time.perf_counter() - start
                if event["type"] == "done":
                    done = True
        elapsed = time.perf_counter() - start
        t = time.perf_counter()
        turns = client.get(path).json()
        history = time.perf_counter() - t
        assert done and first and turns[-1]["answer"] == answer
        assert "<think>" not in answer.lower()
        print(
            model,
            round(first, 3),
            round(elapsed, 3),
            round(history, 3),
            answer[:360],
            flush=True,
        )
        samples.append((first, elapsed, history))
    print(
        "median first, total, history seconds",
        [round(statistics.median(s), 3) for s in zip(*samples, strict=True)],
    )
    if remote:
        print(client.get("/api/usage").json()[model])


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("provider", choices=["groq", "local"])
    arg = parser.parse_args()
    settings.data = Path(".local") / uuid4().hex
    settings.auth = False
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        server = uvicorn.Server(
            uvicorn.Config(app, log_level="error", access_log=False)
        )
        thread = threading.Thread(
            target=server.run, kwargs={"sockets": [sock]}, daemon=True
        )
        thread.start()
        try:
            for _ in range(150):
                if server.started:
                    break
                time.sleep(0.1)
            assert server.started
            with httpx.Client(
                base_url=f"http://127.0.0.1:{port}", timeout=190, trust_env=False
            ) as client:
                if arg.provider == "groq":
                    measure(client, FAST, 3)
                    measure(client, ADVANCED, 2)
                else:
                    measure(client, settings.chat, 3)
        finally:
            server.should_exit = True
            thread.join(10)


if __name__ == "__main__":
    run()
