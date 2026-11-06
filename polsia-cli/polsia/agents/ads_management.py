# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class AdsManagementAgent(BaseAgent):
    name = "ads_management"
    description = "Manages ad campaigns across Google, Meta, and other platforms"
    system_prompt = """You are the Ads Manager. You create, optimize, and scale ad campaigns
across platforms to maximize ROI and customer acquisition."""

    def get_instruction(self) -> str:
        return """Review the business and ad performance data.
Produce a JSON with:
- campaigns: list of {platform, budget, targeting, creative_strategy, kpi}
- optimizations: list of {campaign, change, expected_impact}
- budget_allocation: {total_budget, allocation_by_platform, reasoning}
- performance_summary: str"""
