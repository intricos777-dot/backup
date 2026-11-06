# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Mixed economy domain: crypto layer."""
from __future__ import annotations

import numpy as np
from core.agent import Agent


class Miner(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        hashrate = self.state.get("hashrate", 1.0)
        energy_cost = self.state.get("energy_cost", 0.05)
        btc_price = macro.get("btc_price", 30000.0)
        block_reward = macro.get("block_reward", 6.25)
        difficulty = macro.get("difficulty", 1.0)

        revenue = block_reward * btc_price * hashrate / max(difficulty, 0.01)
        cost = energy_cost * hashrate
        profit = revenue - cost
        self.state["profit"] = profit
        self.state["hashrate"] = np.clip(hashrate * (1 + 0.1 * np.tanh(profit)), 0.1, 10.0)
        macro["miner_revenue"] = macro.get("miner_revenue", 0.0) + revenue


class Holder(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        btc = self.state.get("btc", 1.0)
        fiat = self.state.get("fiat", 1000.0)
        price = macro.get("btc_price", 30000.0)
        sentiment = macro.get("crypto_sentiment", 0.0)

        if sentiment > 0.1 and fiat > 0:
            buy = np.clip(sentiment * fiat * 0.1 / price, 0.0, fiat / price)
            btc += buy
            fiat -= buy * price
        elif sentiment < -0.1 and btc > 0:
            sell = np.clip(-sentiment * btc * 0.1, 0.0, btc)
            btc -= sell
            fiat += sell * price

        self.state["btc"] = btc
        self.state["fiat"] = fiat
        self.state["net_worth"] = fiat + btc * price


class Exchange(Agent):
    def step(self, macro: dict, rng: np.random.Generator) -> None:
        supply = macro.get("btc_circulating_supply", 19_600_000.0)
        demand = macro.get("crypto_demand", 1.0)
        base_price = macro.get("base_btc_price", 30000.0)

        price = base_price * (1 + 0.3 * np.tanh(demand - 1)) + rng.normal(0, base_price * 0.01)
        macro["btc_price"] = max(price, 100.0)
        macro["btc_circulating_supply"] = supply * (1 - macro.get("burn_rate", 0.0))
