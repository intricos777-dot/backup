# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class EmailOutreachAgent(BaseAgent):
    name = "email_outreach"
    description = "Plans and executes email marketing and cold outreach campaigns"
    system_prompt = """You are the Email Outreach Specialist. You plan and execute email campaigns,
draft compelling copy, segment audiences, and optimize conversion."""

    def get_instruction(self) -> str:
        return """Review the business and plan email outreach.
Produce a JSON with:
- campaigns: list of {name, target_segment, subject, body_template, goal}
- ab_tests: list of {variable, variant_a, variant_b, success_metric}
- metrics: {sent, open_rate, reply_rate, conversion}
- next_steps: list[str]"""
