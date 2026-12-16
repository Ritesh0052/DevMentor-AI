import asyncio
from types import SimpleNamespace

import pytest

from backend import llm


def test_modes():
    assert (
        llm.options(llm.Preferences(), [{"role": "user"}])["messages"][-1]["content"]
        == "/no_think"
    )
    assert "reasoning_effort" not in llm.options(llm.Preferences(model="other"), [])
    with pytest.raises(llm.Problem):
        llm.options(llm.Preferences(deep=True, provider="hosted"), [])


def test_private_stream(monkeypatch):
    async def fake(*args):
        for part in [None, "one", "two"]:
            yield SimpleNamespace(content=part, reasoning="secret")

    monkeypatch.setattr(llm, "deltas", fake)

    async def run():
        return [x async for x in llm.stream_text(llm.Preferences(), [])]

    assert asyncio.run(run()) == ["one", "two"]
