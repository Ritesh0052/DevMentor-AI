"""Exercise a temporary loopback MCP server and a public weather query."""

import asyncio
import socket

import uvicorn

from backend import agent, bridge
from backend.config import settings
from backend.llm import Preferences
from backend.server import server


async def run():
    p = Preferences(mcp=True, external=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        settings.mcp_url = f"http://127.0.0.1:{sock.getsockname()[1]}/mcp"
        service = uvicorn.Server(
            uvicorn.Config(server.streamable_http_app(), log_level="warning")
        )
        task = asyncio.create_task(service.serve(sockets=[sock]))
        try:
            async with asyncio.timeout(12):
                while not service.started:
                    if task.done():
                        await task
                    await asyncio.sleep(0.05)
            tools = await bridge.discover(p)
            assert "mcp_http_text_metrics" in tools and "mcp_http_github" not in tools
            result = await bridge.invoke(
                "mcp_http_text_metrics", {"text": "two words"}, p
            )
            assert result["words"] == 2
            print("HTTP MCP discovery, permissions and call passed", flush=True)
        finally:
            service.should_exit = True
            await task
    result = await agent.execute(
        "weather", {"latitude": 51.5, "longitude": -0.12}, "local", p
    )
    assert isinstance(result["current"]["temperature_2m"], (int, float))
    print("Open-Meteo returned a numeric current temperature")


if __name__ == "__main__":
    asyncio.run(run())
