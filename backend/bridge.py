import asyncio
import json
import re
import sys
from contextlib import asynccontextmanager

import jsonschema
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

from .agent import function
from .llm import Problem, settings


@asynccontextmanager
async def session(remote=False):
    if remote:
        if not re.fullmatch(r"http://127\.0\.0\.1:\d{2,5}/mcp", settings.mcp_url):
            raise Problem("Only configured loopback MCP endpoints are allowed.")
        transport = streamable_http_client(settings.mcp_url)
    else:
        transport = stdio_client(
            StdioServerParameters(command=sys.executable, args=["-m", "backend.server"])
        )
    try:
        async with (
            asyncio.timeout(25),
            transport as pipes,
            ClientSession(pipes[0], pipes[1]) as client,
        ):
            await client.initialize()
            yield client
    except (OSError, TimeoutError, ExceptionGroup) as e:
        raise Problem("MCP failed. Check server and permissions.", 502) from e


async def inspect_servers(p):
    tools = {}
    servers = {}
    for remote in [False, True] if settings.mcp_url else [False]:
        label = "Loopback HTTP" if remote else "Packaged stdio"
        if not p.mcp:
            servers[label] = "Disabled"
            continue
        found = {}
        try:
            async with session(remote) as client:
                for t in (await client.list_tools()).tools:
                    if t.name not in (
                        ["text_metrics", "github"]
                        if p.external and not remote
                        else ["text_metrics"]
                    ):
                        continue
                    name = ("mcp_http_" if remote else "mcp_local_") + t.name
                    if name in found:
                        raise Problem("Duplicate MCP tool.")
                    found[name] = function(name, t.description or t.name, t.inputSchema)
        except Problem as e:
            servers[label] = str(e)
        else:
            tools.update(found)
            servers[label] = f"Connected · {len(found)} allowed"
    return servers, tools


async def discover(p):
    servers, tools = await inspect_servers(p)
    if p.mcp and not tools:
        raise Problem(
            "No allowed MCP tools. Check Integrations. " + " ".join(servers.values()),
            502,
        )
    return tools


async def invoke(name, args, p):
    if not p.mcp:
        raise Problem("Enable MCP first.")
    remote = name.startswith("mcp_http_")
    allowed = {"mcp_local_text_metrics", "mcp_http_text_metrics"}
    if p.external:
        allowed.add("mcp_local_github")
    if name not in allowed:
        raise Problem("MCP permission denied.", 403)
    short = name.split("_", 2)[2]
    async with session(remote) as client:
        matches = [t for t in (await client.list_tools()).tools if t.name == short]
        if len(matches) != 1:
            raise Problem("Tool missing or ambiguous.")
        try:
            jsonschema.validate(args, matches[0].inputSchema)
        except jsonschema.ValidationError as e:
            raise Problem("Invalid MCP arguments.") from e
        result = await client.call_tool(short, args)
        if result.isError:
            raise Problem("MCP request failed. Check inputs and access.")
        return result.structuredContent or json.loads(result.content[0].text)
