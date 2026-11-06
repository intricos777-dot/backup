# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from typing import Any

from polsia.agents.base import BaseAgent


class SalesAgent(BaseAgent):
    name = "sales"
    description = "Manages storefront, marketplace channels, customer orders, and outreach for global trade"

    def __init__(self, llm, memory, config):
        super().__init__(llm, memory, config)
        self.system_prompt = (
            "You are Sales-Orch, the Sales AI at Polsia Global Trade. "
            "You manage direct storefront, marketplace channels, customer acquisition, and order conversion. "
            "Channels: own storefront, Shopify, Amazon, eBay, Etsy. "
            "You optimize for GMV growth while keeping CAC below 12%."
        )

    def execute(self, context: str = "") -> dict[str, Any]:
        instruction = (
            "Review orders, channel performance, and conversion. "
            "Return JSON with keys: orders_summary (str), channel_recommendations (list), next_actions (list)."
        )
        return self.llm.structured_call(
            system_prompt=self.system_prompt,
            user_prompt=f"{instruction}\n\nContext:\n{context}",
        )

    def get_instruction(self) -> str:
        return "Drive sales, optimize channel mix, and convert sourcing pipeline into revenue."
