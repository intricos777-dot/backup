# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import click
import json
import os
from datetime import datetime, timezone

from polsia.config import Config
from polsia.core.memory import Memory
from polsia.core.llm import LLMInterface
from polsia.agents.orchestrator import OrchestratorAgent
from polsia.agents.sourcing import SourcingAgent
from polsia.agents.logistics import LogisticsAgent
from polsia.agents.compliance import ComplianceAgent
from polsia.agents.pricing import PricingAgent
from polsia.agents.sales import SalesAgent
from polsia.agents.finance import FinanceAgent


AGENT_MAP = {
    "orchestrator": OrchestratorAgent,
    "sourcing": SourcingAgent,
    "logistics": LogisticsAgent,
    "compliance": ComplianceAgent,
    "pricing": PricingAgent,
    "sales": SalesAgent,
    "finance": FinanceAgent,
}


def _build_agent(name: str, cfg: Config):
    llm = cfg.llm()
    memory = cfg.memory()
    cls = AGENT_MAP[name]
    return cls(llm, memory, cfg.data)


@click.group()
def cli():
    pass


@cli.command()
@click.option("--agent", default="orchestrator")
def start(agent: str):
    cfg = Config()
    a = _build_agent(agent, cfg)
    result = a.run()
    click.echo(json.dumps(result, indent=2, default=str))


@cli.command()
@click.option("--agent", default="orchestrator")
def run(agent: str):
    cfg = Config()
    a = _build_agent(agent, cfg)
    result = a.run()
    click.echo(json.dumps(result, indent=2, default=str))


@cli.command()
def agents():
    for name, cls in AGENT_MAP.items():
        click.echo(f"{name}: {cls.description}")


@cli.command()
@click.argument("question")
def ask(question: str):
    cfg = Config()
    a = _build_agent("orchestrator", cfg)
    result = a.run(context=question)
    click.echo(json.dumps(result, indent=2, default=str))


@cli.command()
def status():
    cfg = Config()
    mem = cfg.memory()
    states = {}
    for name in AGENT_MAP:
        states[name] = mem.get_agent_state(name)
    click.echo(json.dumps(states, indent=2, default=str))


@cli.command()
def log():
    cfg = Config()
    mem = cfg.memory()
    events = mem.state.get("events", [])[-50:]
    click.echo(json.dumps(events, indent=2, default=str))


@cli.command()
def config():
    cfg = Config()
    click.echo(json.dumps(cfg.data, indent=2))


@cli.command()
@click.argument("key")
@click.argument("value")
def set(key: str, value: str):
    import yaml
    cfg = Config()
    cfg.data[key] = value
    os.makedirs(os.path.dirname(cfg.path), exist_ok=True)
    with open(cfg.path, "w", encoding="utf-8") as f:
        yaml.safe_dump(cfg.data, f)
    click.echo(f"set {key}={value}")


@cli.command()
def dashboard():
    import webbrowser
    webbrowser.open("http://127.0.0.1:8778")


if __name__ == "__main__":
    cli()
