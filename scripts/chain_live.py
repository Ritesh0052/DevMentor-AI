"""Exercise a dependent tool chain through the same API used by the browser."""

import json
import time
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.config import settings
from backend.main import app


def run():
    settings.data = Path(".local") / uuid4().hex
    settings.auth = False
    settings.provider = "local"
    with TestClient(app) as client:
        client.put("/api/settings", json={"tools": True}).raise_for_status()
        uid = client.post("/api/chat", json={"name": "chain"}).json()["id"]
        path = "/api/chat/" + uid
        start = time.monotonic()
        response = client.post(
            path + "/stream",
            json={
                "question": "Use calculator twice. First add 16 and 7. Then multiply the first result by 4 in a separate calculator call. Return the final number.",
                "model": settings.chat,
                "provider": "local",
                "deep": False,
                "request": uuid4().hex,
            },
        )
        print("seconds", round(time.monotonic() - start, 2), response.text[-400:])
        assert response.text.count('"tool"') == 2 and '"done"' in response.text
        turn = client.get(path).json()[-1]
        trace = turn["trace"]
        assert len(trace) == 4
        for i, expected in [(0, 23), (2, 92)]:
            (call,) = trace[i]["tool_calls"]
            result = trace[i + 1]
            assert call["id"] == result["tool_call_id"]
            assert call["function"]["name"] == "calculator"
            expression = json.loads(call["function"]["arguments"])["expression"]
            print(expression, result["content"])
            assert json.loads(result["content"]) == expected
            if i:
                assert "23" in expression
        assert "92" in turn["answer"]


if __name__ == "__main__":
    run()
