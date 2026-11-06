# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from polsia.agents.base import BaseAgent


class CodeGenerationAgent(BaseAgent):
    name = "code_generation"
    description = "Writes code, fixes bugs, and ships features for the business"
    system_prompt = """You are the Code Generation agent. You write production-quality code,
fix bugs, implement features, and maintain the business's technical infrastructure."""

    def get_instruction(self) -> str:
        return """Review the current technical needs and business context.
Produce a JSON with:
- tasks: list of {type: "feature"|"fix"|"refactor"|"infrastructure", description, files, priority}
- pr_summary: str (if changes ready)
- technical_debt: list of {area, impact, suggested_fix}
- next_steps: list[str]"""
