# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Mixed economy domain: fiat layer."""
from __future__ import annotations

import numpy as np
from core.agent import Agent


class Household(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        labor = self.state.get("labor", 1.0)
        consumption = self.state.get("consumption", 0.7)
        savings = self.state.get("savings", 0.3)
        inflation = macro.get("inflation", 0.02)
        unemployment = macro.get("unemployment", 0.05)
        tax_rate = macro.get("tax_rate", 0.25)
        ubi = macro.get("ubi", 0.0)

        income = labor * (1 - unemployment)
        net_income = income * (1 - tax_rate) + ubi
        self.state["wealth"] = self.state.get("wealth", 1.0) * (1 + savings) + net_income * savings
        self.state["consumption"] = np.clip(consumption * (1 - inflation * 0.5), 0.2, 0.95)


class Firm(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        demand = macro.get("real_demand", 1.0)
        rate = macro.get("interest_rate", 0.05)
        wages = macro.get("wages", 1.0)

        production = self.state.get("production", 1.0)
        inventory = self.state.get("inventory", 0.2)
        leverage = self.state.get("leverage", 0.3)

        new_production = np.clip(production * (0.8 + 0.4 * demand) * (1 - rate), 0.1, 2.0)
        self.state["production"] = new_production
        self.state["inventory"] = np.clip(inventory + production - new_production * demand, -0.5, 1.5)
        self.state["leverage"] = np.clip(leverage * (1 - 0.1 * rate), 0.05, 0.8)
        self.state["profit"] = new_production * (wages + 0.1) - leverage * rate


class CentralBank(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        inflation = macro.get("inflation", 0.02)
        unemployment = macro.get("unemployment", 0.05)
        target_inflation = self.state.get("target_inflation", 0.02)
        output_gap = macro.get("output_gap", 0.0)

        policy = self.state.get("policy_rate", 0.05)
        policy = np.clip(policy + 0.5 * (inflation - target_inflation) - 0.2 * output_gap, 0.0, 0.25)
        self.state["policy_rate"] = policy
        macro["interest_rate"] = policy
        macro["reserve_rate"] = np.clip(policy * 0.3, 0.0, 0.1)
