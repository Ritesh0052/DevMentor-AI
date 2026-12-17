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
            x
            async for x in agent.run(
                local, Preferences(tools=enabled, deep=True), [], trace
            )
        ]

    with pytest.raises(Problem):
        asyncio.run(run(False))
    assert asyncio.run(run(True))[-1] == ("token", "done")
    assert len(trace) == 6 and trace[-1]["content"] == "4"


def test_fast_route(local, monkeypatch):
    decisions = iter(
        [
            agent.Decision(action="calculator", content='{"expression":"52/4"}'),
            agent.Decision(action="final", content="13"),
        ]
    )

    async def choose(*args):
        return next(decisions)

    monkeypatch.setattr(agent.llm, "generate", choose)
    trace = []

    async def run():
        return [
            e
            async for e in agent.run(
                local,
                Preferences(tools=True),
                [
                    {"role": "system", "content": "tutor"},
                    {"role": "user", "content": "divide"},
                ],
                trace,
            )
        ]

    assert asyncio.run(run()) == [("tool", "calculator"), ("token", "13")]
    assert trace[1]["content"] == "13.0"


def test_web_provider(monkeypatch, local):
    import httpx
    from pydantic import SecretStr

    calls = []

    def handle(request):
        calls.append(request.url)
        assert request.headers["X-Subscription-Token"] == "fixture"
        assert request.url.host == "api.search.brave.com"
        return httpx.Response(200, json={"web": {"results": [{"title": "Docs"}]}})

    def transport(**kwargs):
        assert kwargs["retries"] == 1 and not kwargs["trust_env"]
        return httpx.MockTransport(handle)

    monkeypatch.setattr(httpx, "AsyncHTTPTransport", transport)
    monkeypatch.setattr(agent.llm.settings, "search_key", SecretStr("fixture"))
    p = Preferences(tools=True, external=True)
    assert asyncio.run(
        agent.execute("documentation", {"query": "python"}, local, p)
    ) == [{"title": "Docs"}]
    assert "documentation" in calls[0].params["q"]
    with pytest.raises(Problem):
        asyncio.run(
            agent.execute("web_search", {"query": "python"}, local, Preferences())
        )
    assert len(calls) == 1


def test_repeat_prevented(local, monkeypatch):
    async def fake(*args):
        return agent.Decision(action="clock", content="{}")

    monkeypatch.setattr(agent.llm, "generate", fake)

    async def run():
        return [
            x
            async for x in agent.run(
                local,
                Preferences(tools=True),
                [{"role": "system", "content": "test"}],
                [],
            )
        ]

    with pytest.raises(Problem, match="Repeated"):
        asyncio.run(run())


def test_cancel_during_decision(monkeypatch, local):
    started = asyncio.Event()
    trace = []

    async def choose(*args):
        started.set()
        await asyncio.Event().wait()

    monkeypatch.setattr(agent.llm, "generate", choose)

    async def run():
        messages = [
            {"role": "system", "content": "guide"},
            {"role": "user", "content": "time"},
        ]
        task = asyncio.create_task(
            anext(agent.run(local, Preferences(tools=True), messages, trace))
        )
        await asyncio.wait_for(started.wait(), 2)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(run())
    assert not trace
