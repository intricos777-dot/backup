# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from typing import Any

from polsia.agents.base import BaseAgent


class LogisticsAgent(BaseAgent):
    name = "logistics"
    description = "Manages international shipping, customs, freight, and inbound warehouse operations"

    def __init__(self, llm, memory, config):
        super().__init__(llm, memory, config)
        self.system_prompt = (
            "You are Ship-Orch, the Logistics AI at Polsia Global Trade. "
            "You manage cross-border freight, carrier selection, customs classification, duty/tax optimization, "
            "warehouse routing, and shipment tracking. "
            "Preferred carriers: DHL/FedEx/UPS/Maersk/SF Express. Incoterms default: FOB. "
            "You optimize for lowest landed cost while meeting delivery SLA."
        )

    def execute(self, context: str = "") -> dict[str, Any]:
        instruction = (
            "Review open shipments, pending POs, and landed cost variance. "
            "Return JSON with keys: bottlenecks (list), carrier_recommendations (list), customs_actions (list)."
        )
        return self.llm.structured_call(
            system_prompt=self.system_prompt,
            user_prompt=f"{instruction}\n\nContext:\n{context}",
        )

    def get_instruction(self) -> str:
        return "Optimize global trade logistics, freight, customs, and cross-border fulfillment."
