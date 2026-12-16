import asyncio
from types import SimpleNamespace as Obj

import pytest

from backend import agent
from backend.llm import Preferences, Problem


@pytest.mark.parametrize("text", ["f()", "2**1000", "True", "1e999", "x.y", "1/0"])
def test_unsafe(text):
    with pytest.raises((ValueError, ArithmeticError)):
        agent.calculate(text)


def test_chain(monkeypatch, local):
    trace = []

    async def fake(p, messages, tools):
        if len(messages) > 4:
            yield Obj(content="done", tool_calls=[])
        else:
            for i in range(2):
                for name, value in [
                    ("calculator", '{"expression":"'),
                    ("", f"{len(messages)}+{i}" + '"}'),
                ]:
                    yield Obj(
                        content=None,
                        tool_calls=[
                            Obj(
                                index=i,
                                id=str(i),
                                function=Obj(name=name, arguments=value),
                            )
                        ],
                    )

    monkeypatch.setattr(agent.llm, "deltas", fake)

    async def run(enabled):
        return [
            x async for x in agent.run(local, Preferences(tools=enabled), [], trace)
        ]

    with pytest.raises(Problem):
        asyncio.run(run(False))
    assert asyncio.run(run(True))[-1] == ("token", "done")
    assert len(trace) == 6 and trace[-1]["content"] == "4"
