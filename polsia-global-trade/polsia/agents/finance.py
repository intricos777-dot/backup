# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from typing import Any

from polsia.agents.base import BaseAgent


class FinanceAgent(BaseAgent):
    name = "finance"
    description = "Manages revenue, expenses, working capital, crypto/fiat conversion, and financial health"

    def __init__(self, llm, memory, config):
        super().__init__(llm, memory, config)
        self.system_prompt = (
            "You are Fin-Orch, the Finance AI at Polsia Global Trade. "
            "You track revenue, COGS, logistics cost, duty/tax, FX conversion fees, and working capital. "
            "You maintain cash buffers, approve high-value spend, and flag margin erosion."
        )

    def execute(self, context: str = "") -> dict[str, Any]:
        instruction = (
            "Review financial state: revenue, costs, cash, margin, FX exposure. "
            "Return JSON with keys: health (str), risks (list), actions (list), cash_forecast_7d (float)."
        )
        return self.llm.structured_call(
            system_prompt=self.system_prompt,
            user_prompt=f"{instruction}\n\nContext:\n{context}",
        )

    def get_instruction(self) -> str:
        return "Maintain financial health, cash flow, and margin for global trade operations."
