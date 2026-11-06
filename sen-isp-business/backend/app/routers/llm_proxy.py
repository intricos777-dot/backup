#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""SEN ISP LLM Proxy Router — OpenAI-compatible /v1/chat/completions proxy.

Routes Hermes (and any OpenAI-compatible client) through free-tier backend
APIs.  Backends are tried in priority order until one succeeds; the proxy
offers a single stable local endpoint so upstream clients never touch provider
failures directly.

Backends (configured via env, resolved at request time):
  1. xai      — xAI / GROK        (XAI_API_KEY)            [free tier]
  2. openrouter — OpenRouter     (OPENROUTER_API_KEY)      [free tier]
  3. hf       — HuggingFace IP   (HF_TOKEN)                [free tier]
  4. ollama   — local Ollama     (none — loopback only)    [offline fallback]

Environment
-----------
  SEN_LLM_DEFAULT_MODEL        Model name to send to backends when the client
                               omits ``model`` (default: ``grok-2-1212``).
  SEN_LLM_BACKEND_PRIORITY     Comma-separated backend names in priority order.
                               Default: ``xai,openrouter,hf,ollama``.
  SEN_LLM_TIMEOUT_SECONDS      Per-backend request timeout (default: 30).
  SEN_LLM_API_KEY              Optional shared API key — if set, every request
                               MUST present ``Authorization: Bearer <key>``.
                               When empty / unset the proxy is open (local-only
                               meant to sit behind sen-ISP hotspot auth).
  SEN_LLM_ALLOWED_MODELS       Optional comma-separated allowlist.  When set
                               only these model strings are accepted.

Debug
------
  SEN_LLM_DEBUG_LOG            Path to append request/response debug logs.
                               Default: unset (no debug logging).
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from typing import Any, Callable

import httpx

from fastapi import APIRouter, Depends, Header, Request, HTTPException
from pydantic import BaseModel, Field

logger = logging.getLogger("sen.llm")

router = APIRouter(tags=["llm"])

# ── Config (read once at import; safe because env is process-global) ───────

_DEFAULT_MODEL = os.environ.get("SEN_LLM_DEFAULT_MODEL", "grok-2-1212")

_BACKEND_PRIORITY_STR = os.environ.get(
    "SEN_LLM_BACKEND_PRIORITY", "xai,openrouter,hf,ollama"
).strip()
_BACKEND_PRIORITY = [b.strip() for b in _BACKEND_PRIORITY_STR.split(",") if b.strip()]

_TIMEOUT = float(os.environ.get("SEN_LLM_TIMEOUT_SECONDS", "30"))
_API_KEY = os.environ.get("SEN_LLM_API_KEY", "").strip()
_ALLOWED_MODELS_STR = os.environ.get("SEN_LLM_ALLOWED_MODELS", "").strip()
_ALLOWED_MODELS = (
    {m.strip() for m in _ALLOWED_MODELS_STR.split(",") if m.strip()}
    if _ALLOWED_MODELS_STR
    else None
)
_DEBUG_LOG = os.environ.get("SEN_LLM_DEBUG_LOG", "").strip()

# ── Backend definitions ─────────────────────────────────────────────────────

_BACKEND_URLS: dict[str, str] = {
    "xai": os.environ.get("XAI_BASE_URL", "https://api.x.ai/v1"),
    "openrouter": os.environ.get(
        "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
    ),
    "hf": os.environ.get("HF_BASE_URL", "https://router.huggingface.co/v1"),
    "ollama": os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434/v1"),
}

_BACKEND_KEY_ENV: dict[str, str] = {
    "xai": "XAI_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "hf": "HF_TOKEN",
    "ollama": "",  # no key required
}


def _backend_key(name: str) -> str:
    return os.environ.get(_BACKEND_KEY_ENV.get(name, ""), "").strip()


def _backend_url(name: str) -> str:
    return _BACKEND_URLS.get(name, "").strip()


def _is_backend_available(name: str) -> bool:
    """Return True when the backend has a resolvable URL and (if needed) a key."""
    url = _backend_url(name)
    if not url:
        return False
    if name != "ollama" and not _backend_key(name):
        return False
    return True


# ── Request / response models ───────────────────────────────────────────────

class ChatCompletionRequest(BaseModel):
    model: str | None = None
    messages: list[dict[str, Any]] = Field(..., min_length=1)
    temperature: float | None = Field(None, ge=0.0, le=2.0)
    top_p: float | None = Field(None, ge=0.0, le=1.0)
    max_tokens: int | None = Field(None, gt=0)
    stream: bool = False
    stop: str | list[str] | None = None
    user: str | None = None
    extra_body: dict[str, Any] = Field(default_factory=dict)


# ── Auth guard ──────────────────────────────────────────────────────────────

async def _check_auth(authorization: str | None = Header(default=None)) -> None:
    if not _API_KEY:
        raise HTTPException(
            status_code=503,
            detail="LLM proxy API key not configured",
        )
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing API key")
    if authorization.split(" ", 1)[1].strip() != _API_KEY:
        raise HTTPException(status_code=403, detail="invalid API key")


# ── Model allowlist guard ───────────────────────────────────────────────────

def _check_model(model: str) -> str:
    if _ALLOWED_MODELS and model not in _ALLOWED_MODELS:
        raise HTTPException(
            status_code=400,
            detail=f"model '{model}' not in allowed list. "
            f"Set SEN_LLM_ALLOWED_MODELS or use a permitted model.",
        )
    return model


# ── Core proxy logic ────────────────────────────────────────────────────────

def _build_backends() -> list[tuple[str, str, str]]:
    """Return list of (name, url, key) for backends that are configured."""
    backends = []
    for name in _BACKEND_PRIORITY:
        url = _backend_url(name)
        if not url:
            continue
        key = _backend_key(name)
        if name != "ollama" and not key:
            continue
        backends.append((name, url, key))
    return backends


def _build_headers(backend_key: str, client_headers: dict[str, str] | None) -> dict[str, str]:
    headers: dict[str, str] = {}
    if backend_key:
        headers["Authorization"] = f"Bearer {backend_key}"
    # Forward a few selected client headers that some backends use for
    # routing / billing attribution (OpenRouter especially).
    if client_headers:
        for h in ("HTTP-Referer", "X-Title", "OpenAI-Organization"):
            v = client_headers.get(h)
            if v:
                headers[h] = v
    return headers


def _build_url(backend_url: str, path: str) -> str:
    """Join backend base URL and path, avoiding double slashes."""
    base = backend_url.rstrip("/")
    return f"{base}/{path.lstrip('/')}"


async def _proxy_to_backend(
    backend_name: str,
    backend_url: str,
    backend_key: str,
    client_headers: dict[str, str] | None,
    payload: dict[str, Any],
    timeout: float,
) -> tuple[int, dict[str, Any] | None, str | None]:
    """Send a single non-streaming request to one backend.

    Returns (status_code, json_body_or_none, error_message_or_none).
    """
    url = _build_url(backend_url, "chat/completions")
    headers = _build_headers(backend_key, client_headers)
    headers["Content-Type"] = "application/json"
    headers["Accept"] = "application/json"

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(url, json=payload, headers=headers)
        try:
            body = await resp.json()
        except Exception:
            body = None
        return resp.status_code, body, None
    except httpx.TimeoutException:
        return 0, None, f"{backend_name} timed out after {timeout}s"
    except httpx.RequestError as e:
        return 0, None, f"{backend_name} request error: {e}"
    except Exception as e:
        return 0, None, f"{backend_name} unexpected: {e}"


async def _proxy_stream_to_backend(
    backend_name: str,
    backend_url: str,
    backend_key: str,
    client_headers: dict[str, str] | None,
    payload: dict[str, Any],
    timeout: float,
    send: Callable[[dict[str, Any]], Any],
) -> bool:
    """Stream SSE from one backend through the ``send`` callback.

    Returns True on success, False on failure.
    """
    url = _build_url(backend_url, "chat/completions")
    headers = _build_headers(backend_key, client_headers)
    headers["Content-Type"] = "application/json"
    headers["Accept"] = "text/event-stream"

    try:
        async with httpx.AsyncClient(timeout=timeout, stream=True) as client:
            resp = await client.post(url, json=payload, headers=headers)
            if resp.status_code != 200:
                await send(
                    {
                        "type": "error",
                        "content": f"{backend_name} returned {resp.status_code}",
                    }
                )
                await send({"type": "close"})
                return False
            async for chunk in resp.aiter_text():
                if chunk:
                    await send(
                        {
                            "type": "http.response.body",
                            "body": chunk.encode("utf-8"),
                            "more_body": True,
                        }
                    )
            await send({"type": "close"})
            return True
    except httpx.TimeoutException:
        await send(
            {
                "type": "error",
                "content": f"{backend_name} timed out after {timeout}s",
            }
        )
        await send({"type": "close"})
        return False
    except httpx.RequestError as e:
        await send(
            {
                "type": "error",
                "content": f"{backend_name} request error: {e}",
            }
        )
        await send({"type": "close"})
        return False
    except Exception as e:
        await send(
            {
                "type": "error",
                "content": f"{backend_name} unexpected: {e}",
            }
        )
        await send({"type": "close"})
        return False


def _log_debug(label: str, data: Any) -> None:
    if not _DEBUG_LOG:
        return
    try:
        line = json.dumps({"ts": time.time(), "label": label, "data": data}, default=str)
        with open(_DEBUG_LOG, "a") as f:
            f.write(line + "\n")
    except Exception:
        pass


# ── Router endpoints ────────────────────────────────────────────────────────

@router.get("/llm/health", dependencies=[Depends(_check_auth)])
async def llm_health():
    """Return backend availability and the default model."""
    backends = []
    for name in _BACKEND_PRIORITY:
        available = _is_backend_available(name)
        backends.append(
            {
                "name": name,
                "available": available,
                "url": _backend_url(name) or "(unset)",
                "key_configured": bool(name != "ollama" and _backend_key(name)),
            }
        )
    return {
        "service": "sen-isp-llm-proxy",
        "default_model": _DEFAULT_MODEL,
        "backends": backends,
        "priority": _BACKEND_PRIORITY,
    }


@router.post("/v1/chat/completions")
async def chat_completions(
    request: Request,
    body: ChatCompletionRequest,
    authorization: str | None = Header(default=None),
):
    """OpenAI-compatible chat completions proxy with automatic backend failover."""
    await _check_auth(authorization)

    model = body.model or _DEFAULT_MODEL
    model = _check_model(model)

    # Build the payload we'll send to every backend.
    payload: dict[str, Any] = {
        "model": model,
        "messages": body.messages,
    }
    if body.temperature is not None:
        payload["temperature"] = body.temperature
    if body.top_p is not None:
        payload["top_p"] = body.top_p
    if body.max_tokens is not None:
        payload["max_tokens"] = body.max_tokens
    if body.stop is not None:
        payload["stop"] = body.stop
    if body.user is not None:
        payload["user"] = body.user
    # Forward extra_body fields under the "extra_body" key so backends that
    # understand them (e.g. OpenRouter's provider routing) get them.
    if body.extra_body:
        payload["extra_body"] = body.extra_body

    client_headers = {
        k: v for k, v in request.headers.items()
        if k.lower() in ("http-referer", "x-title", "openai-organization")
    }

    _log_debug("proxy_request", {"model": model, "backend_priority": _BACKEND_PRIORITY})

    if body.stream:
        return await _handle_stream(model, payload, client_headers)

    # Non-streaming: try each backend in priority order.
    backends = _build_backends()
    last_error = None
    for name, url, key in backends:
        status, resp_body, err = await _proxy_to_backend(
            name, url, key, client_headers, payload, _TIMEOUT
        )
        _log_debug("backend_result", {"backend": name, "status": status, "err": err})
        if status == 200 and resp_body is not None:
            # Rewrite the model field to the canonical model name the client
            # asked for (some backends echo a different internal name).
            if isinstance(resp_body, dict) and "model" in resp_body:
                resp_body["model"] = model
            return resp_body
        if err:
            last_error = err
        elif resp_body is not None and "error" in resp_body:
            last_error = f"{name}: {resp_body['error'].get('message', str(resp_body['error']))}"

    # All backends failed — return a synthetic OpenAI-format error.
    return {
        "error": {
            "message": f"all backends failed. last: {last_error}",
            "type": "service_unavailable",
            "code": 503,
        }
    }


async def _handle_stream(
    model: str,
    payload: dict[str, Any],
    client_headers: dict[str, str] | None,
):
    """Stream chat completions from the first available backend."""

    async def stream_sender(send: callable[[dict[str, Any]], Any]):
        backends = _build_backends()
        last_error = None
        for name, url, key in backends:
            _log_debug("stream_backend", {"backend": name})
            ok = await _proxy_stream_to_backend(
                name, url, key, client_headers, payload, _TIMEOUT, send
            )
            if ok:
                return
            last_error = f"{name} stream failed"
        # All backends failed.
        await send(
            {
                "type": "http.response.body",
                "body": json.dumps(
                    {
                        "id": f"chatcmpl-error",
                        "object": "chat.completion",
                        "created": int(time.time()),
                        "model": model,
                        "choices": [
                            {
                                "index": 0,
                                "message": {
                                    "role": "assistant",
                                    "content": f"Error: {last_error or 'no backends available'}",
                                },
                                "finish_reason": "stop",
                            }
                        ],
                        "usage": None,
                    }
                ).encode("utf-8"),
                "more_body": False,
            }
        )
        await send({"type": "close"})

    return await _stream_response(model, stream_sender)


async def _stream_response(model: str, sender_coro):
    """Return an SSE streaming response that drives ``sender_coro``."""
    from starlette.responses import StreamingResponse

    async def event_generator():
        queue: asyncio.Queue = asyncio.Queue()

        async def send(event: dict):
            await queue.put(event)

        task = asyncio.ensure_future(sender_coro())

        try:
            while True:
                event = await queue.get()
                if event["type"] == "close":
                    break
                if event["type"] == "error":
                    yield f"data: {json.dumps(event)}\n\n"
                    break
                if event["type"] == "http.response.body":
                    body = event.get("body", b"")
                    if body:
                        yield body.decode("utf-8", errors="replace")
                    if not event.get("more_body", False):
                        break
        finally:
            if not task.done():
                task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/llm/backends", dependencies=[Depends(_check_auth)])
async def llm_backends():
    """Return the list of configured backends and their status."""
    return {
        "backends": [
            {
                "name": name,
                "available": _is_backend_available(name),
                "url": _backend_url(name) or "(unset)",
                "has_key": bool(name != "ollama" and _backend_key(name)),
            }
            for name in _BACKEND_PRIORITY
        ]
    }
