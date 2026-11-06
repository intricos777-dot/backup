# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from polsia.agents.base import BaseAgent
from polsia.agents.orchestrator import OrchestratorAgent
from polsia.agents.social_media import SocialMediaAgent
from polsia.agents.competitor_research import CompetitorResearchAgent
from polsia.agents.email_outreach import EmailOutreachAgent
from polsia.agents.ads_management import AdsManagementAgent
from polsia.agents.customer_support import CustomerSupportAgent
from polsia.agents.code_generation import CodeGenerationAgent
from polsia.agents.business_planning import BusinessPlanningAgent
from polsia.agents.finance import FinanceAgent
from polsia.core.llm import LLMInterface
from polsia.core.memory import Memory

AGENT_MAP = {
    "orchestrator": OrchestratorAgent,
    "social_media": SocialMediaAgent,
    "competitor_research": CompetitorResearchAgent,
    "email_outreach": EmailOutreachAgent,
    "ads_management": AdsManagementAgent,
    "customer_support": CustomerSupportAgent,
    "code_generation": CodeGenerationAgent,
    "business_planning": BusinessPlanningAgent,
    "finance": FinanceAgent,
}

# Register production and logistics agents from Aerovora Industries
_AERO_PATH = "/home/livings/Projects/aerovora-industries/agents"
if _AERO_PATH not in sys.path:
    sys.path.insert(0, _AERO_PATH)

try:
    from polsia_production import ProductionAgent
    from polsia_logistics import LogisticsAgent
    AGENT_MAP["production"] = ProductionAgent
    AGENT_MAP["logistics"] = LogisticsAgent
except ImportError as e:
    pass


def create_agent(name: str, llm: LLMInterface, memory: Memory, config: dict) -> BaseAgent:
    cls = AGENT_MAP.get(name)
    if not cls:
        raise ValueError(f"Unknown agent: {name}. Available: {list(AGENT_MAP.keys())}")
    return cls(llm=llm, memory=memory, config=config)


def run_agent(name: str, llm: LLMInterface, memory: Memory, config: dict, context: str = "") -> dict:
    agent = create_agent(name, llm, memory, config)
    return agent.run(context=context)
