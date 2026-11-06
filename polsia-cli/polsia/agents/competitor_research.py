# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class CompetitorResearchAgent(BaseAgent):
    name = "competitor_research"
    description = "Monitors competitors, market trends, and identifies opportunities"
    system_prompt = """You are the Competitor Research Analyst. You monitor competitors,
track market trends, and identify strategic opportunities for the business."""

    def get_instruction(self) -> str:
        return """Analyze the competitive landscape for this business.
Produce a JSON with:
- competitors: list of {name, threat_level, recent_moves, weaknesses}
- opportunities: list of {area, description, expected_impact}
- threats: list of {threat, severity, suggested_response}
- market_insights: str"""
