# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Orchestrate a single trial: initialize agents and step the economy."""
from __future__ import annotations

import numpy as np
from core.agent import Agent
from domains.mixed_economy.fiat import Household, Firm, CentralBank
from domains.mixed_economy.crypto import Miner, Holder, Exchange
from domains.mixed_economy.zeigiest_policy import ZeigiestPolicy


def build_agents(rng: np.random.Generator, inputs: dict) -> list[Agent]:
    n_households = int(inputs.get("n_households", 20))
    n_firms = int(inputs.get("n_firms", 10))
    n_miners = int(inputs.get("n_miners", 5))
    n_holders = int(inputs.get("n_holders", 20))

    agents: list[Agent] = [CentralBank(id=0, kind="central_bank", state={"target_inflation": 0.02})]
    for i in range(n_households):
        agents.append(Household(id=len(agents), kind="household", state={
            "labor": 1.0, "consumption": 0.7, "savings": 0.3, "wealth": 1.0
        }))
    for i in range(n_firms):
        agents.append(Firm(id=len(agents), kind="firm", state={
            "production": 1.0, "inventory": 0.2, "leverage": 0.3
        }))
    for i in range(n_miners):
        agents.append(Miner(id=len(agents), kind="miner", state={
            "hashrate": 1.0, "energy_cost": 0.05
        }))
    for i in range(n_holders):
        agents.append(Holder(id=len(agents), kind="holder", state={
            "btc": 1.0, "fiat": 1000.0
        }))
    agents.append(Exchange(id=len(agents), kind="exchange", state={}))
    agents.append(ZeigiestPolicy(id=len(agents), kind="zeigiest_policy"))
    return agents


def simulate(inputs: dict, rng: np.random.Generator, steps: int) -> dict:
    agents = build_agents(rng, inputs)

    macro = {
        "inflation": 0.02,
        "unemployment": 0.05,
        "btc_price": inputs.get("base_btc_price", 30000.0),
        "btc_circulating_supply": inputs.get("btc_supply", 19_600_000.0),
        "crypto_demand": 1.0,
        "btc_volatility": 0.05,
        "block_reward": inputs.get("block_reward", 6.25),
        "difficulty": 1.0,
        "gdp": 0.0,
        "wages": 1.0,
        "output_gap": 0.0,
        "real_demand": 1.0,
        "burn_rate": 0.0,
        "base_btc_price": inputs.get("base_btc_price", 30000.0),
    }

    history: list[dict] = []
    for t in range(steps):
        macro["crypto_demand"] += rng.normal(0, 0.05)
        macro["crypto_demand"] = float(np.clip(macro["crypto_demand"], 0.2, 3.0))
        macro["btc_volatility"] = float(np.clip(macro["btc_volatility"] + rng.normal(0, 0.005), 0.01, 0.5))
        macro["real_demand"] = float(np.clip(macro["real_demand"] + rng.normal(0, 0.02), 0.5, 2.0))

        for agent in agents:
            agent.step(macro, rng)

        production = sum(getattr(a, "state", {}).get("production", 0.0) for a in agents if a.kind == "firm")
        macro["gdp"] = macro.get("gdp", 0.0) + production
        macro["output_gap"] = float(np.clip(macro["real_demand"] - 1.0, -0.5, 0.5))
        macro["difficulty"] = macro.get("difficulty", 1.0) * (1 + 0.01 * macro["btc_volatility"])

        history.append({
            "gdp": production,
            "btc_price": macro["btc_price"],
            "inflation": macro["inflation"],
            "unemployment": macro["unemployment"],
            "btc_volatility": macro["btc_volatility"],
            "policy_rate": macro.get("interest_rate", 0.05),
        })

    return {"history": history, **macro}
