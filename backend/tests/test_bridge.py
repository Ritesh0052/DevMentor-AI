import asyncio

import pytest

from backend import bridge
from backend.llm import Preferences, Problem


def test_stdio():
    p = Preferences(mcp=True)
    tools = asyncio.run(bridge.discover(p))
    name = "mcp_local_text_metrics"
    assert name in tools
    assert asyncio.run(bridge.invoke(name, {"text": "one two"}, p))["words"] == 2
    with pytest.raises(Problem):
        asyncio.run(bridge.invoke("mcp_local_bad", {}, p))
    with pytest.raises(Problem):
        asyncio.run(bridge.invoke(name, {}, Preferences()))


def test_optional_server_failure(monkeypatch):
    monkeypatch.setattr(bridge.settings, "mcp_url", "https://example.invalid/mcp")
    status, tools = asyncio.run(bridge.inspect_servers(Preferences(mcp=True)))
    assert "Connected" in status["Packaged stdio"]
    assert "loopback" in status["Loopback HTTP"]
    assert "mcp_local_text_metrics" in tools and "mcp_http_text_metrics" not in tools
