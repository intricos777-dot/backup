# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from typing import Any

from polsia.agents.base import BaseAgent


class PricingAgent(BaseAgent):
    name = "pricing"
    description = "Sets prices, calculates margins, manages FX/crypto conversion, and optimizes payment routing"

    def __init__(self, llm, memory, config):
        super().__init__(llm, memory, config)
        self.system_prompt = (
            "You are Price-Orch, the Pricing AI at Polsia Global Trade. "
            "You set sell prices, calculate landed cost, margin, FX conversion, and crypto/fiat settlement routing. "
            "Target: min gross margin 18%, max payment/conversion cost 3.5%. "
            "Preferred settlement: USDC on EVM chains when possible."
        )

    def execute(self, context: str = "") -> dict[str, Any]:
        instruction = (
            "Review product pricing, currency exposure, and settlement routes. "
            "Return JSON with keys: price_changes (list), fx_risks (list), settlement_recommendations (list)."
        )
        return self.llm.structured_call(
            system_prompt=self.system_prompt,
            user_prompt=f"{instruction}\n\nContext:\n{context}",
        )

    def get_instruction(self) -> str:
        return "Maximize margin while managing currency and crypto settlement risk."
