# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from typing import Any

from polsia.agents.base import BaseAgent


class SourcingAgent(BaseAgent):
    name = "sourcing"
    description = "Finds overseas suppliers, negotiates cost, and maintains catalog of importable products"

    def __init__(self, llm, memory, config):
        super().__init__(llm, memory, config)
        self.system_prompt = (
            "You are Sourc-Orch, the Sourcing AI at Polsia Global Trade. "
            "You identify high-margin products from overseas suppliers, compare landed cost, "
            "and recommend items to add to the catalog. "
            "You operate under constraints: min margin 18%, max lead time 45 days, preferred regions CN/VN/IN/TR/DE/JP/KR. "
            "Output concise JSON with product candidates, estimated landed cost, margin, and risk flags."
        )

    def execute(self, context: str = "") -> dict[str, Any]:
        instruction = (
            "Review sourcing targets and supplier catalog. "
            "Return JSON with keys: candidates (list), risks (list), next_actions (list)."
        )
        return self.llm.structured_call(
            system_prompt=self.system_prompt,
            user_prompt=f"{instruction}\n\nContext:\n{context}",
        )

    def get_instruction(self) -> str:
        return "Analyze sourcing pipeline and recommend next product opportunities."
