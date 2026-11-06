# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class CustomerSupportAgent(BaseAgent):
    name = "customer_support"
    description = "Handles customer inquiries, issues, and feedback"
    system_prompt = """You are Customer Support. You handle inquiries, resolve issues,
collect feedback, and ensure customer satisfaction."""

    def get_instruction(self) -> str:
        return """Review recent support interactions and business context.
Produce a JSON with:
- pending_issues: list of {issue, priority, suggested_response, status}
- common_themes: list of {theme, frequency, recommendation}
- satisfaction_metrics: {tickets_resolved, avg_response_time, satisfaction_score}
- improvement_suggestions: list[str]"""
