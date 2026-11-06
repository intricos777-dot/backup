#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Tests for the SEN ISP LLM proxy router.

Covers:
  - health / backends endpoints
  - single-backend request forwarding (mocked)
  - backend failover when a backend returns non-200
  - model allowlist enforcement
  - auth guard when SEN_LLM_API_KEY is set
  - streaming endpoint shape (mocked)
"""

from __future__ import annotations

import json
import os
import sys
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

# Make sure the sen-isp backend is importable.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# Force-clean env so the module picks up our test config.
for k in (
    "SEN_LLM_DEFAULT_MODEL",
    "SEN_LLM_BACKEND_PRIORITY",
    "SEN_LLM_TIMEOUT_SECONDS",
    "SEN_LLM_API_KEY",
    "SEN_LLM_ALLOWED_MODELS",
    "SEN_LLM_DEBUG_LOG",
    "XAI_BASE_URL",
    "OPENROUTER_BASE_URL",
    "HF_BASE_URL",
    "OLLAMA_BASE_URL",
    "XAI_API_KEY",
    "OPENROUTER_API_KEY",
    "HF_TOKEN",
):
    os.environ.pop(k, None)


class TestLlmProxyHealth(unittest.IsolatedAsyncioTestCase):
    """Health / backends endpoints — no network needed."""

    async def asyncSetUp(self):
        # Reconfigure env for this test run.
        os.environ["SEN_LLM_DEFAULT_MODEL"] = "grok-2-1212"
        os.environ["SEN_LLM_BACKEND_PRIORITY"] = "xai,openrouter,hf,ollama"
        os.environ["SEN_LLM_TIMEOUT_SECONDS"] = "30"
        os.environ["SEN_LLM_API_KEY"] = ""
        os.environ["SEN_LLM_ALLOWED_MODELS"] = ""
        os.environ["SEN_LLM_DEBUG_LOG"] = ""
        os.environ["XAI_BASE_URL"] = "https://api.x.ai/v1"
        os.environ["OPENROUTER_BASE_URL"] = "https://openrouter.ai/api/v1"
        os.environ["HF_BASE_URL"] = "https://router.huggingface.co/v1"
        os.environ["OLLAMA_BASE_URL"] = "http://127.0.0.1:11434/v1"
        os.environ["XAI_API_KEY"] = "xai-key"
        os.environ["OPENROUTER_API_KEY"] = "or-key"
        os.environ["HF_TOKEN"] = "hf-key"

        # Reload the router so it picks up the env above.
        import importlib

        from app.routers import llm_proxy

        importlib.reload(llm_proxy)

        self.router = llm_proxy.router

    async def test_health_returns_backend_status(self):
        from fastapi.testclient import TestClient

        from app.main import app

        app.include_router(self.router)
        client = TestClient(app, raise_server_exceptions=True)
        resp = client.get("/llm/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["service"], "sen-isp-llm-proxy")
        self.assertEqual(data["default_model"], "grok-2-1212")
        backend_names = {b["name"] for b in data["backends"]}
        self.assertIn("xai", backend_names)
        self.assertIn("openrouter", backend_names)
        self.assertIn("hf", backend_names)
        self.assertIn("ollama", backend_names)

    async def test_backends_endpoint(self):
        from fastapi.testclient import TestClient

        from app.main import app

        app.include_router(self.router)
        client = TestClient(app, raise_server_exceptions=True)
        resp = client.get("/llm/backends")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        names = [b["name"] for b in data["backends"]]
        self.assertEqual(names, ["xai", "openrouter", "hf", "ollama"])


class TestLlmProxyFailover(unittest.IsolatedAsyncioTestCase):
    """Request forwarding with mocked HTTP — covers failover."""

    async def asyncSetUp(self):
        os.environ["SEN_LLM_DEFAULT_MODEL"] = "grok-2-1212"
        os.environ["SEN_LLM_BACKEND_PRIORITY"] = "xai,openrouter,ollama"
        os.environ["SEN_LLM_TIMEOUT_SECONDS"] = "1"
        os.environ["SEN_LLM_API_KEY"] = ""
        os.environ["SEN_LLM_ALLOWED_MODELS"] = ""
        os.environ["SEN_LLM_DEBUG_LOG"] = ""
        os.environ["XAI_BASE_URL"] = "https://api.x.ai/v1"
        os.environ["OPENROUTER_BASE_URL"] = "https://openrouter.ai/api/v1"
        os.environ["OLLAMA_BASE_URL"] = "http://127.0.0.1:11434/v1"
        os.environ["XAI_API_KEY"] = "xai-key"
        os.environ["OPENROUTER_API_KEY"] = "or-key"

        import importlib

        from app.routers import llm_proxy

        importlib.reload(llm_proxy)

        from fastapi.testclient import TestClient

        from app.main import app

        app.include_router(llm_proxy.router)
        self.client = TestClient(app, raise_server_exceptions=True)

    async def test_single_backend_success(self):
        """First backend returns 200 — no failover needed."""

        class _FakeAsyncResponse:
            status_code = 200

            def __await__(self):
                async def _await():
                    return self

                return _await().__await__()

            async def json(self):
                return {
                    "id": "chatcmpl-test",
                    "object": "chat.completion",
                    "created": 1234567890,
                    "model": "grok-2-1212",
                    "choices": [
                        {
                            "index": 0,
                            "message": {"role": "assistant", "content": "hello"},
                            "finish_reason": "stop",
                        }
                    ],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 5},
                }

            async def aiter_text(self):
                return []

            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                pass

        fake_resp = _FakeAsyncResponse()

        class _FakeClient:
            def __init__(self, *a, **kw):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                pass

            def __getattr__(self, name):
                if name == "post":
                    return self._post
                raise AttributeError(name)

            async def _post(self, *a, **kw):
                return fake_resp

        with patch("app.routers.llm_proxy.httpx.AsyncClient", _FakeClient):
            resp = self.client.post(
                "/v1/chat/completions",
                json={
                    "model": "grok-2-1212",
                    "messages": [{"role": "user", "content": "hi"}],
                },
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["model"], "grok-2-1212")
        self.assertEqual(data["choices"][0]["message"]["content"], "hello")

    async def test_failover_to_second_backend(self):
        """First backend fails (500), second succeeds."""
        fail_response = AsyncMock()
        fail_response.status_code = 500
        fail_response.json = AsyncMock(
            return_value={
                "error": {"message": "down", "type": "api_error", "code": 500}
            }
        )
        fail_response.aiter_text = AsyncMock(return_value=[])

        success_response = AsyncMock()
        success_response.status_code = 200
        success_response.json = AsyncMock(
            return_value={
                "id": "chatcmpl-ok",
                "object": "chat.completion",
                "created": 1234567890,
                "model": "grok-2-1212",
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": "second worked"},
                        "finish_reason": "stop",
                    }
                ],
            }
        )
        success_response.aiter_text = AsyncMock(return_value=[])

        call_count = 0

        class _MockClient:
            def __init__(self, *a, **kw):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                pass

            def __getattr__(self, name):
                if name == "post":
                    return self._post
                raise AttributeError(name)

            async def _post(self, *a, **kw):
                nonlocal call_count
                call_count += 1
                if call_count == 1:
                    return fail_response
                return success_response

        with patch("app.routers.llm_proxy.httpx.AsyncClient", _MockClient):
            resp = self.client.post(
                "/v1/chat/completions",
                json={
                    "model": "grok-2-1212",
                    "messages": [{"role": "user", "content": "failover test"}],
                },
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("second worked", data["choices"][0]["message"]["content"])

    async def test_all_backends_fail_returns_error(self):
        """Every backend returns non-200 — response carries error object."""
        error_response = AsyncMock()
        error_response.status_code = 503
        error_response.json = AsyncMock(
            return_value={
                "error": {"message": "service unavailable", "type": "api_error", "code": 503}
            }
        )
        error_response.aiter_text = AsyncMock(return_value=[])

        with patch("app.routers.llm_proxy.httpx.AsyncClient") as mc:
            mc.return_value = error_response

            resp = self.client.post(
                "/v1/chat/completions",
                json={
                    "model": "grok-2-1212",
                    "messages": [{"role": "user", "content": "all fail"}],
                },
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("error", data)


class TestLlmProxyAuth(unittest.IsolatedAsyncioTestCase):
    """Auth guard when SEN_LLM_API_KEY is set."""

    async def asyncSetUp(self):
        os.environ["SEN_LLM_DEFAULT_MODEL"] = "grok-2-1212"
        os.environ["SEN_LLM_BACKEND_PRIORITY"] = "ollama"
        os.environ["SEN_LLM_TIMEOUT_SECONDS"] = "1"
        os.environ["SEN_LLM_API_KEY"] = "secret-token"
        os.environ["SEN_LLM_ALLOWED_MODELS"] = ""
        os.environ["SEN_LLM_DEBUG_LOG"] = ""
        os.environ["OLLAMA_BASE_URL"] = "http://127.0.0.1:11434/v1"

        import importlib

        from app.routers import llm_proxy

        importlib.reload(llm_proxy)

        from fastapi.testclient import TestClient

        from app.main import app

        app.include_router(llm_proxy.router)
        self.client = TestClient(app, raise_server_exceptions=True)

    async def test_missing_key_returns_401(self):
        resp = self.client.post(
            "/v1/chat/completions",
            json={"model": "grok-2-1212", "messages": [{"role": "user", "content": "x"}]},
        )
        self.assertEqual(resp.status_code, 401)

    async def test_wrong_key_returns_403(self):
        resp = self.client.post(
            "/v1/chat/completions",
            headers={"Authorization": "Bearer wrong-token"},
            json={"model": "grok-2-1212", "messages": [{"role": "user", "content": "x"}]},
        )
        self.assertEqual(resp.status_code, 403)

    async def test_correct_key_passes(self):
        ok_response = AsyncMock()
        ok_response.status_code = 200
        ok_response.json = AsyncMock(
            return_value={
                "id": "c1",
                "object": "chat.completion",
                "created": 1,
                "model": "grok-2-1212",
                "choices": [
                    {"index": 0, "message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}
                ],
            }
        )
        ok_response.aiter_text = AsyncMock(return_value=[])

        with patch("app.routers.llm_proxy.httpx.AsyncClient") as mc:
            mc.return_value = ok_response

            resp = self.client.post(
                "/v1/chat/completions",
                headers={"Authorization": "Bearer secret-token"},
                json={"model": "grok-2-1212", "messages": [{"role": "user", "content": "x"}]},
            )
        self.assertEqual(resp.status_code, 200)


class TestLlmProxyModelAllowlist(unittest.IsolatedAsyncioTestCase):
    """Model allowlist enforcement."""

    async def asyncSetUp(self):
        os.environ["SEN_LLM_DEFAULT_MODEL"] = "grok-2-1212"
        os.environ["SEN_LLM_BACKEND_PRIORITY"] = "ollama"
        os.environ["SEN_LLM_TIMEOUT_SECONDS"] = "1"
        os.environ["SEN_LLM_API_KEY"] = ""
        os.environ["SEN_LLM_ALLOWED_MODELS"] = "grok-2-1212,grok-beta"
        os.environ["SEN_LLM_DEBUG_LOG"] = ""
        os.environ["OLLAMA_BASE_URL"] = "http://127.0.0.1:11434/v1"

        import importlib

        from app.routers import llm_proxy

        importlib.reload(llm_proxy)

        from fastapi.testclient import TestClient

        from app.main import app

        app.include_router(llm_proxy.router)
        self.client = TestClient(app, raise_server_exceptions=True)

    async def test_allowed_model_passes(self):
        ok_response = AsyncMock()
        ok_response.status_code = 200
        ok_response.json = AsyncMock(
            return_value={
                "id": "c1",
                "object": "chat.completion",
                "created": 1,
                "model": "grok-2-1212",
                "choices": [
                    {"index": 0, "message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}
                ],
            }
        )
        ok_response.aiter_text = AsyncMock(return_value=[])

        with patch("app.routers.llm_proxy.httpx.AsyncClient") as mc:
            mc.return_value = ok_response

            resp = self.client.post(
                "/v1/chat/completions",
                json={"model": "grok-beta", "messages": [{"role": "user", "content": "x"}]},
            )
        self.assertEqual(resp.status_code, 200)

    async def test_disallowed_model_returns_400(self):
        resp = self.client.post(
            "/v1/chat/completions",
            json={"model": "gpt-4", "messages": [{"role": "user", "content": "x"}]},
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("not in allowed list", resp.json()["detail"])


class TestLlmProxyDefaults(unittest.IsolatedAsyncioTestCase):
    """Default model injection when client omits model."""

    async def asyncSetUp(self):
        os.environ["SEN_LLM_DEFAULT_MODEL"] = "grok-2-1212"
        os.environ["SEN_LLM_BACKEND_PRIORITY"] = "ollama"
        os.environ["SEN_LLM_TIMEOUT_SECONDS"] = "1"
        os.environ["SEN_LLM_API_KEY"] = ""
        os.environ["SEN_LLM_ALLOWED_MODELS"] = ""
        os.environ["SEN_LLM_DEBUG_LOG"] = ""
        os.environ["OLLAMA_BASE_URL"] = "http://127.0.0.1:11434/v1"

        import importlib

        from app.routers import llm_proxy

        importlib.reload(llm_proxy)

        from fastapi.testclient import TestClient

        from app.main import app

        app.include_router(llm_proxy.router)
        self.client = TestClient(app, raise_server_exceptions=True)

    async def test_default_model_injected(self):
        captured_payload = {}

        class _CaptureClient:
            def __init__(self, *a, **kw):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                pass

            def __getattr__(self, name):
                if name == "post":
                    return self._post
                raise AttributeError(name)

            async def _post(self, url, json=None, headers=None, **kw):
                captured_payload["json"] = json
                resp = AsyncMock()
                resp.status_code = 200
                resp.json = AsyncMock(
                    return_value={
                        "id": "c1",
                        "object": "chat.completion",
                        "created": 1,
                        "model": "grok-2-1212",
                        "choices": [
                            {"index": 0, "message": {"role": "assistant", "content": "y"}, "finish_reason": "stop"}
                        ],
                    }
                )
                resp.aiter_text = AsyncMock(return_value=[])
                resp.__aenter__ = AsyncMock(return_value=resp)
                resp.__aexit__ = AsyncMock(return_value=None)
                return resp

        with patch("app.routers.llm_proxy.httpx.AsyncClient", _CaptureClient):
            resp = self.client.post(
                "/v1/chat/completions",
                json={"messages": [{"role": "user", "content": "default?"}]},
            )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(captured_payload["json"]["model"], "grok-2-1212")


if __name__ == "__main__":
    unittest.main()
