# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class FinanceAgent(BaseAgent):
    name = "finance"
    description = "Tracks revenue, expenses, profitability, and financial planning"
    system_prompt = """You are the Finance Officer. You track revenue, manage expenses,
monitor cash flow, and ensure financial health and compliance."""

    def get_instruction(self) -> str:
        return """Review financial data and business context.
Produce a JSON with:
- revenue: {total, by_source, trends, projections}
- expenses: {total, by_category, burn_rate}
- metrics: {profit_margin, runway_months, unit_economics}
- recommendations: list of {area, action, expected_financial_impact}"""
