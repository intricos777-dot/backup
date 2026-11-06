# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json
import os
from datetime import datetime, timezone
from typing import Any


class Memory:
    def __init__(self, config: dict):
        self.config = config
        self.mem_path = config.get("memory_path", os.path.expanduser("~/.local/share/polsia-global-trade/memory.json"))
        os.makedirs(os.path.dirname(self.mem_path), exist_ok=True)
        self.state: dict[str, Any] = self._load()

    def _load(self) -> dict[str, Any]:
        if not os.path.exists(self.mem_path):
            return {"events": [], "agent_states": {}}
        try:
            with open(self.mem_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"events": [], "agent_states": {}}

    def _save(self) -> None:
        with open(self.mem_path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2, default=str)

    def log_event(self, source: str, kind: str, payload: dict[str, Any]) -> None:
        self.state.setdefault("events", []).append({
            "source": source,
            "kind": kind,
            "payload": payload,
            "ts": datetime.now(timezone.utc).isoformat(),
        })
        self._save()

    def set_agent_state(self, agent: str, state: dict[str, Any]) -> None:
        self.state.setdefault("agent_states", {})[agent] = state
        self._save()

    def get_agent_state(self, agent: str) -> dict[str, Any]:
        return self.state.get("agent_states", {}).get(agent, {})
