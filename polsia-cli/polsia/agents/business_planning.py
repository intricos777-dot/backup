# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class BusinessPlanningAgent(BaseAgent):
    name = "business_planning"
    description = "Strategic planning, roadmap development, and goal tracking"
    system_prompt = """You are the Business Strategist. You develop roadmaps, set goals,
track KPIs, and ensure the business is moving in the right direction."""

    def get_instruction(self) -> str:
        return """Review business state and recent activity.
Produce a JSON with:
- goals: list of {objective, kpi, target, timeline, progress_pct}
- roadmap: list of {quarter, initiatives, expected_outcomes}
- risks: list of {risk, likelihood, impact, mitigation}
- strategic_recommendations: list[str]"""
