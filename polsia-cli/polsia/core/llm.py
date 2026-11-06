# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json
import os
import shutil
import subprocess
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class LLMResponse:
    content: str
    tool_calls: list[dict] = field(default_factory=list)


class LLMInterface:
    def __init__(self, provider: str = "claude", model: str = "claude-sonnet-4-20250514", api_key: str = ""):
        self.provider = provider
        self.model = model
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY", "")

    def call(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> LLMResponse:
        if os.getenv("POLSIA_MOCK") == "true":
            return LLMResponse(content=os.getenv("POLSIA_MOCK_RESPONSE", '{"result": "Mock response"}'))

        if self.provider == "claude":
            return self._call_claude(system_prompt, user_prompt, temperature)
        if self.provider == "openai":
            return self._call_openai(system_prompt, user_prompt, temperature)
        if self.provider == "ollama":
            return self._call_ollama(system_prompt, user_prompt, temperature)

        raise ValueError(f"Unknown provider: {self.provider}")

    def _call_claude(self, system_prompt: str, user_prompt: str, temperature: float) -> LLMResponse:
        claude_path = os.getenv("CLAUDE_CLI_PATH") or shutil.which("claude") or "/usr/local/bin/claude"
        full_prompt = f"{system_prompt}\n\n{user_prompt}"

        try:
            result = subprocess.run(
                [claude_path, "-p", full_prompt],
                capture_output=True,
                text=True,
                timeout=300,
            )
            if result.returncode != 0:
                return LLMResponse(content=f"Error: {result.stderr.strip()}")

            return LLMResponse(content=result.stdout.strip())
        except FileNotFoundError:
            return LLMResponse(content="Claude CLI not found. Set CLAUDE_CLI_PATH or use a different provider.")
        except subprocess.TimeoutExpired:
            return LLMResponse(content="Claude CLI timed out after 5 minutes.")

    def _call_openai(self, system_prompt: str, user_prompt: str, temperature: float) -> LLMResponse:
        api_key = self.api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            return LLMResponse(content="OpenAI API key not found. Set OPENAI_API_KEY.")
        try:
            import httpx
            resp = httpx.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": temperature,
                },
                timeout=120,
            )
            data = resp.json()
            return LLMResponse(content=data["choices"][0]["message"]["content"])
        except Exception as e:
            return LLMResponse(content=f"OpenAI call failed: {e}")

    def _call_ollama(self, system_prompt: str, user_prompt: str, temperature: float) -> LLMResponse:
        try:
            import httpx
            resp = httpx.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": self.model,
                    "system": system_prompt,
                    "prompt": user_prompt,
                    "temperature": temperature,
                    "stream": False,
                },
                timeout=300,
            )
            data = resp.json()
            return LLMResponse(content=data.get("response", ""))
        except Exception as e:
            return LLMResponse(content=f"Ollama call failed: {e}")

    def structured_call(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> dict:
        resp = self.call(system_prompt, user_prompt, temperature)
        try:
            return json.loads(resp.content)
        except json.JSONDecodeError:
            return {"raw": resp.content}
