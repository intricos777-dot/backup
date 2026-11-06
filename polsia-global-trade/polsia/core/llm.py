# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from typing import Any, Optional
import os


class LLMInterface:
    def __init__(self, config: dict):
        self.config = config
        self.provider = config.get("llm_provider", os.getenv("POLSIA_LLM_PROVIDER", "mock"))
        self.model = config.get("llm_model", os.getenv("POLSIA_LLM_MODEL", "mock"))
        self.mock = os.getenv("POLSIA_MOCK", "false").lower() == "true" or self.provider == "mock"

    def structured_call(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        if self.mock:
            return {"raw": "mock response", "ok": True}
        raise NotImplementedError(f"LLM provider '{self.provider}' not wired in this scaffold.")
