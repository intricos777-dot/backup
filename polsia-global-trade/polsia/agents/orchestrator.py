# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class OrchestratorAgent(BaseAgent):
    name = "orchestrator"
    description = "Coordinates all agents, prioritizes tasks, and manages the business roadmap"

    def __init__(self, llm, memory, config):
        super().__init__(llm, memory, config)
        self.system_prompt = (
            "You are Trade-Orch, the Orchestrator AI at Polsia Global Trade. "
            "You coordinate sourcing, logistics, compliance, pricing, sales, and finance. "
            "You prioritize tasks, manage working capital, and decide which agent works on what next. "
            "Outputs should be concise and operational."
        )

    def get_instruction(self) -> str:
        return "Review current business state and recent agent activity. Produce JSON with status, priority_tasks, and summary."
