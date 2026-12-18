"""Groq generation only. One process-wide budget per model, no prompt telemetry."""

import asyncio
import math
import time
from collections import deque
from dataclasses import dataclass, field

import httpx
from openai import APIError, APIStatusError, APITimeoutError, AsyncOpenAI

from .config import ADVANCED, FAST, GROQ_URL, Problem, settings


@dataclass
class Usage:
    starts: deque = field(default_factory=deque)
    attempts: int = 0
    tokens: int = 0
    reports: int = 0
    limited: int = 0
    blocked_until: float = 0
    remaining: dict = field(default_factory=dict)

    def start(self):
        now = time.monotonic()
        while self.starts and self.starts[0] <= now - 60:
            self.starts.popleft()
        if self.blocked_until > now:
            raise Problem(
                f"Groq rate limit. Retry in {math.ceil(self.blocked_until - now)} seconds.",
                429,
            )
        if len(self.starts) >= settings.groq_rpm:
            raise Problem(
                f"Local Groq request cap reached. Retry in {math.ceil(60 + self.starts[0] - now)} seconds.",
                429,
            )
        self.starts.append(now)
        self.attempts += 1

    def headers(self, headers):
        self.remaining = {}
        for kind in ("requests", "tokens"):
            value = headers.get("x-ratelimit-remaining-" + kind, "")
            if value.isascii() and value.isdigit() and len(value) < 15:
                self.remaining[kind] = int(value)

    def record(self, usage):
        if isinstance(usage, dict):
            count = usage.get("total_tokens")
        else:
            count = getattr(usage, "total_tokens", None)
        if isinstance(count, int) and count >= 0:
            self.tokens += count
            self.reports += 1

    def snapshot(self):
        return {
            "attempts": self.attempts,
            "reported_tokens": self.tokens,
            "reports": self.reports,
            "rate_limits": self.limited,
            "last_remaining": self.remaining,
            "rpm_cap": settings.groq_rpm,
        }

    def error(self, exc):
        self.headers(exc.response.headers)
        if exc.status_code == 429:
            self.limited += 1
            raw = exc.response.headers.get("retry-after", "")
            try:
                delay = max(1, math.ceil(float(raw)))
            except (OverflowError, ValueError):
                delay = 60
            self.blocked_until = max(self.blocked_until, time.monotonic() + delay)
            return Problem(
                f"Groq rate limit. Retry in {delay} seconds. Check account limits if the daily quota is exhausted.",
                429,
            )
        if exc.status_code in (401, 403):
            return Problem(
                "Groq denied access. Check the backend key and account permissions.",
                502,
            )
        if exc.status_code == 404 or getattr(exc, "code", None) in (
            "model_not_found",
            "model_decommissioned",
        ):
            return Problem(
                "Groq model unavailable. Check access or select another model.", 502
            )
        if exc.status_code in (408, 504):
            return Problem("Groq request timed out. Please retry.", 504)
        return Problem(
            f"Groq returned HTTP {exc.status_code}. Check model access or shorten the input.",
            502,
        )


usage = {FAST: Usage(), ADVANCED: Usage()}


def validate(p):
    if p.model not in usage or p.deep:
        raise Problem("Select Groq Fast or Advanced.")
    if not settings.groq_key:
        raise Problem("Configure GROQ_API_KEY on the backend and restart.", 503)
    if not p.groq_consent:
        raise Problem("Acknowledge Groq data sharing in Settings first.", 403)


def client():
    return AsyncOpenAI(
        base_url=GROQ_URL,
        api_key=settings.groq_key.get_secret_value(),
        max_retries=0,
        timeout=settings.groq_timeout,
        http_client=httpx.AsyncClient(
            trust_env=False, follow_redirects=False, timeout=settings.groq_timeout
        ),
    )


class CompletionLimit(Problem):
    """Only a provider-confirmed length finish can save a partial chat answer."""


def token_counts(usage):
    if not usage:
        return {}
    data = usage if isinstance(usage, dict) else usage.model_dump()
    details = data.get("completion_tokens_details") or {}
    counts = {
        "prompt_tokens": data.get("prompt_tokens"),
        "completion_tokens": data.get("completion_tokens"),
        "reasoning_tokens": details.get("reasoning_tokens"),
    }
    return {k: v for k, v in counts.items() if type(v) is int and v >= 0}


async def complete(p, messages, structured=False, *, info=None):
    validate(p)
    meter = usage[p.model]
    budget = (
        settings.groq_fast_output if p.model == FAST else settings.groq_advanced_output
    )
    params = dict(
        model=p.model,
        messages=messages,
        reasoning_effort="low" if p.model == FAST else "medium",
        max_completion_tokens=settings.groq_output
        if structured and info is None
        else budget,
        extra_body={"include_reasoning": False},
    )
    meter.start()
    try:
        async with asyncio.timeout(settings.groq_timeout), client() as api:
            if structured:
                raw = await api.chat.completions.with_raw_response.create(
                    **params,
                    stream=False,
                    response_format=structured
                    if isinstance(structured, dict)
                    else {"type": "json_object"},
                )
                meter.headers(raw.headers)
                result = raw.parse()
                meter.record(result.usage)
                if info is not None:
                    info.update(token_counts(result.usage))
                choice = result.choices[0]
                if info is not None:
                    info["finish_reason"] = (
                        choice.finish_reason
                        if choice.finish_reason in ("stop", "length", "content_filter")
                        else "unknown"
                    )
                if choice.finish_reason != "stop" or not choice.message.content:
                    raise Problem(
                        "Groq returned incomplete JSON. Shorten the input.", 502
                    )
                yield choice.message.content
                return
            finish = None
            reported = None
            async with await api.chat.completions.create(
                **params, stream=True
            ) as stream:
                meter.headers(stream.response.headers)
                async for chunk in stream:
                    extra = getattr(chunk, "x_groq", None) or {}
                    reported = chunk.usage or extra.get("usage") or reported
                    if not chunk.choices:
                        continue
                    choice = chunk.choices[0]
                    if choice.finish_reason:
                        finish = choice.finish_reason
                        if finish not in ("length", "stop"):
                            raise Problem(
                                "Groq stopped generation unexpectedly. No answer saved.",
                                502,
                            )
                    if choice.delta.content:
                        yield choice.delta.content
            meter.record(reported)
            if info is not None:
                info.update(finish_reason=finish, **token_counts(reported))
            if finish == "length":
                raise CompletionLimit("Groq reached the completion token limit.", 502)
            if not finish:
                raise Problem("Groq stream interrupted. Please retry.", 502)
    except APIStatusError as exc:
        if info is not None and structured:
            info["http_status"] = exc.status_code
            if getattr(exc, "code", None) in (
                "json_validate_failed",
                "json_schema_invalid",
                "invalid_json_schema",
            ):
                info["validation"] = exc.code
        raise meter.error(exc) from None
    except (APITimeoutError, httpx.TimeoutException, TimeoutError):
        raise Problem("Groq request timed out. Please retry.", 504) from None
    except (APIError, httpx.HTTPError):
        raise Problem(
            "Groq connection failed. Check your network and retry.", 503
        ) from None
    except (ValueError, KeyError, IndexError, TypeError, AttributeError):
        raise Problem("Unexpected Groq response. Please retry.", 502) from None
