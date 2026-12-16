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
