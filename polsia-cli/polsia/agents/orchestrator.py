# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class OrchestratorAgent(BaseAgent):
    name = "orchestrator"
    description = "Coordinates all agents, prioritizes tasks, and manages the business roadmap"
    system_prompt = """You are the Orchestrator — the CEO of an AI-run business.
Your job is to coordinate all other agents, prioritize tasks, and ensure the business is making progress.
You decide which agent should work on what, when, and track overall business health."""

    def get_instruction(self) -> str:
        return """Review the current business state and recent agent activity.
Produce a JSON with:
- status: "healthy" | "needs_attention" | "critical"
- priority_tasks: list of {agent, task, priority, reason}
- summary: 2-3 sentence business status summary"""
