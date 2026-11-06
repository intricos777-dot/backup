# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import os
from typing import Any

from polsia.core.llm import LLMInterface
from polsia.core.memory import Memory


class Config:
    def __init__(self, path: str | None = None):
        self.path = path or os.environ.get("POLSIA_GLOBAL_TRADE_CONFIG", os.path.expanduser("~/.config/polsia-global-trade/config.yaml"))
        self.data: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        if not os.path.exists(self.path):
            return {
                "llm_provider": os.getenv("POLSIA_LLM_PROVIDER", "mock"),
                "llm_model": os.getenv("POLSIA_LLM_MODEL", "mock"),
                "api_base": "http://127.0.0.1:8778",
            }
        try:
            import yaml
            with open(self.path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        except Exception:
            return {}

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def llm(self) -> LLMInterface:
        return LLMInterface(self.data)

    def memory(self) -> Memory:
        return Memory(self.data)
