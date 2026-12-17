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

CASES = {
    "url": "Design a scalable URL shortening system. Explain the architecture, database schema, collision handling and trade-offs.",
    "lru": "Implement an O(1) average-time LRU cache in Python without OrderedDict. Explain the invariants, handle zero capacity and show a short eviction example.",
    "rag": "Design a multi-tenant RAG architecture. Explain ingestion, permission filtering, retrieval, citation validation, prompt injection defenses and evaluation. Keep it under 400 words.",
    "db": "Design a read-heavy PostgreSQL service that scales with replicas. Explain replication lag, read-your-writes after an update, safe failover and when to shard. Keep it under 400 words.",
    "algorithm": "Explain Dijkstra's algorithm with a binary heap, why its greedy step works, a small worked example, complexity and a negative edge counterexample. Keep it under 400 words.",
    "multipart": "For a distributed job queue explain at-least-once delivery, idempotency, exponential backoff with jitter, poison messages, and how to test crash recovery. Use five short sections.",
}


def measure(client, model, repeats, case=None):
    remote = model in (FAST, ADVANCED)
    prefs = {
        "provider": "groq" if remote else "local",
        "model": model,
        "groq_consent": remote,
    }
    client.put("/api/settings", json=prefs).raise_for_status()
    question = "In one sentence, what is binary search's worst-case time complexity and what must be true of the input?"
    if case:
        question = CASES[case]
    samples = []
    for _ in range(repeats):
        before = client.get("/api/usage").json()[model]["attempts"] if remote else 0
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
        if case:
            turn = turns[-1]
            calls = client.get("/api/usage").json()[model]["attempts"] - before
            print(
                case,
                round(first, 3),
                round(elapsed, 3),
                turn.get("completion_tokens"),
                turn.get("reasoning_tokens"),
                turn.get("finish_reason"),
                calls,
                flush=True,
            )
            (settings.data / (case + ".md")).write_text(answer, encoding="utf8")
            assert (
                calls == 1
                and turn.get("finish_reason") == "stop"
                and answer.count("```") % 2 == 0
            )
            return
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
    parser.add_argument("provider", choices=["groq", "local", "advanced"])
    parser.add_argument("--case", choices=CASES)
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
                if arg.provider == "advanced":
                    print("Synthetic answers", settings.data, flush=True)
                    for i, name in enumerate([arg.case] if arg.case else CASES):
                        if i:
                            time.sleep(22)
                        measure(client, ADVANCED, 1, name)
                elif arg.provider == "groq":
                    measure(client, FAST, 3)
                    measure(client, ADVANCED, 2)
                else:
                    measure(client, settings.chat, 3)
        finally:
            server.should_exit = True
            thread.join(10)


if __name__ == "__main__":
    run()
