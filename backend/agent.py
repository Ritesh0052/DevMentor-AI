import ast
import asyncio
import json
import math
import operator
from datetime import datetime

import httpx
import jsonschema
from pydantic import BaseModel, Field

from . import llm, rag, store
from .llm import Problem

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}


def calculate(expression: str):
    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = node.value
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            value = OPS[type(node.op)](visit(node.left), visit(node.right))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            value = -visit(node.operand)
        else:
            raise ValueError("Unsupported expression")
        if abs(value) > 1e30 or not math.isfinite(value):
            raise ValueError("Out of range")
        return value

    if len(expression) > 150:
        raise ValueError("Too long")
    return visit(ast.parse(expression, mode="eval").body)


class Empty(BaseModel):
    pass


class Math(BaseModel):
    expression: str = Field(max_length=150)


class Query(BaseModel):
    query: str = Field(min_length=1, max_length=250)


class Location(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


def function(name, description, schema):
    return {
        "type": "function",
        "function": {"name": name, "description": description, "parameters": schema},
    }


def registry(p):
    entries = {
        "calculator": ("Arithmetic with + - * / % and parentheses", Math),
        "clock": ("Current date and time", Empty),
        "knowledge": ("Search this user's document library", Query),
        "practice": ("Find previous interview questions by topic", Query),
    }
    if p.external:
        entries["weather"] = ("Current weather at known coordinates", Location)
        if llm.settings.search_key:
            entries.update(
                web_search=("Brave web search", Query),
                documentation=("Search technical documentation", Query),
            )
    return {
        k: function(k, d, {**model.model_json_schema(), "additionalProperties": False})
        for k, (d, model) in entries.items()
    }


async def execute(name, args, owner, p):
    if name == "calculator":
        return calculate(**args)
    if name == "clock":
        return datetime.now().astimezone().isoformat()
    if name == "practice":
        return [
            q["question"]
            for i in store.listing(owner, "interview")
            for q in i["body"]["rounds"]
            if args["query"].lower() in q["question"].lower()
        ][:10]
    if name == "knowledge":
        return await rag.search(
            owner, [i["id"] for i in store.listing(owner, "doc")[:8]], args["query"], p
        )
    if name.startswith("mcp_") and p.mcp:
        from .bridge import invoke

        return await invoke(name, args, p)
    if not p.external:
        raise Problem("External tools disabled.")
    async with httpx.AsyncClient(timeout=10, trust_env=False) as api:
        if name == "weather":
            r = await api.get(
                "https://api.open-meteo.com/v1/forecast",
                params={**args, "current": "temperature_2m,wind_speed_10m"},
            )
            return r.raise_for_status().json()
        if name in ("web_search", "documentation") and llm.settings.search_key:
            q = args["query"] + (
                " official developer documentation" if name == "documentation" else ""
            )
            r = await api.get(
                "https://api.search.brave.com/res/v1/web/search",
                headers={
                    "X-Subscription-Token": llm.settings.search_key.get_secret_value()
                },
                params={"q": q, "count": 4},
            )
            return r.raise_for_status().json()["web"]["results"]
    raise Problem("Unknown tool.")


async def run(owner, p, messages, trace, extra=None):
    tools = registry(p) if p.tools else {}
    tools.update(extra or {})
    seen = set()
    for _ in range(4):
        calls = {}
        answer = ""
        async for delta in llm.deltas(p, messages, tools=list(tools.values())):
            if delta.content:
                answer += delta.content
                if not tools:
                    yield "token", delta.content
            for part in delta.tool_calls or []:
                if part.index not in range(4):
                    raise Problem("Too many tool calls.")
                call = calls.setdefault(
                    part.index,
                    {
                        "id": "",
                        "type": "function",
                        "function": {"name": "", "arguments": ""},
                    },
                )
                if part.id:
                    call["id"] = part.id
                if part.function:
                    call["function"]["name"] += part.function.name or ""
                    call["function"]["arguments"] += part.function.arguments or ""
        if not calls:
            if not answer.strip():
                raise Problem("No final response.", 502)
            if tools:
                yield "token", answer
            return
        if len({c["id"] for c in calls.values()}) != len(calls):
            raise Problem("Duplicate tool ID.")
        batch = [
            {"role": "assistant", "content": None, "tool_calls": list(calls.values())}
        ]
        for call in calls.values():
            f = call["function"]
            name = f["name"]
            if not call["id"] or name not in tools:
                raise Problem("Tool not allowed.")
            try:
                args = json.loads(f["arguments"])
                jsonschema.validate(args, tools[name]["function"]["parameters"])
            except (ValueError, jsonschema.ValidationError) as e:
                raise Problem("Invalid tool arguments.") from e
            key = (name, json.dumps(args, sort_keys=True))
            if key in seen:
                raise Problem("Repeated tool request stopped.")
            seen.add(key)
            yield "tool", name
            try:
                result = await asyncio.wait_for(execute(name, args, owner, p), 30)
            except (
                TimeoutError,
                ArithmeticError,
                SyntaxError,
                ValueError,
                httpx.HTTPError,
                KeyError,
            ) as e:
                raise Problem(f"{name} failed. Check input or service.", 502) from e
            batch.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(result, ensure_ascii=False)[:3000],
                }
            )
        trace.extend(batch)
        messages.extend(batch)
    raise Problem("Tool step limit reached.")
