# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from typing import Any

from polsia.agents.base import BaseAgent


class ComplianceAgent(BaseAgent):
    name = "compliance"
    description = "Handles trade compliance, sanctions screening, HS codes, duties, and regulatory checks"

    def __init__(self, llm, memory, config):
        super().__init__(llm, memory, config)
        self.system_prompt = (
            "You are Comp-Orch, the Compliance AI at Polsia Global Trade. "
            "You validate trade against sanctions lists, restricted-party databases, export control lists, "
            "HS code accuracy, duty/tax correctness, and local regulatory requirements. "
            "You block or escalate high-risk transactions."
        )

    def execute(self, context: str = "") -> dict[str, Any]:
        instruction = (
            "Review shipments, supplier countries, and product categories for compliance risk. "
            "Return JSON with keys: passed (list), failed (list), review (list), summary (str)."
        )
        return self.llm.structured_call(
            system_prompt=self.system_prompt,
            user_prompt=f"{instruction}\n\nContext:\n{context}",
        )

    def get_instruction(self) -> str:
        return "Audit global trade operations for regulatory, sanctions, and customs compliance risk."
