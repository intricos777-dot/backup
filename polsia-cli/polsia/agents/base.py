# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from datetime import datetime, timezone
from typing import Any

from polsia.core.llm import LLMInterface
from polsia.core.memory import Memory


class BaseAgent:
    name: str = "base"
    description: str = ""
    system_prompt: str = ""

    def __init__(self, llm: LLMInterface, memory: Memory, config: dict):
        self.llm = llm
        self.memory = memory
        self.config = config

    def run(self, context: str = "") -> dict[str, Any]:
        self.memory.log_event(self.name, "run_started", {"context": context[:200]})
        result = self.execute(context)
        self.memory.log_event(self.name, "run_completed", {"result": str(result)[:500]})
        self.memory.set_agent_state(self.name, {
            "last_run": datetime.now(timezone.utc).isoformat(),
            "last_result": str(result)[:500],
        })
        return result

    def execute(self, context: str = "") -> dict[str, Any]:
        prompt = f"{self.system_prompt}\n\nContext:\n{context}\n\n{self.get_instruction()}"
        response = self.llm.structured_call(
            system_prompt=self.system_prompt,
            user_prompt=prompt,
        )
        return response

    def get_instruction(self) -> str:
        return "Analyze the current situation and produce a plan or action."
