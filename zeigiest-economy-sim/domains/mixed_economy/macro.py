# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Macro aggregates: compute system-level outputs from agent states."""
from __future__ import annotations

import numpy as np


def aggregate(results: list[dict], macro: dict) -> dict:
    final_macro = macro
    gdp = float(np.mean([r["outputs"].get("gdp", 0.0) for r in results]))
    gini = float(np.mean([r["outputs"].get("gini", 0.4) for r in results]))
    btc_price = final_macro.get("btc_price", 30000.0)
    inflation = final_macro.get("inflation", 0.02)
    unemployment = final_macro.get("unemployment", 0.05)
    crypto_demand = final_macro.get("crypto_demand", 1.0)
    volatility = final_macro.get("btc_volatility", 0.05)

    return {
        "gdp": round(gdp, 2),
        "gini": round(gini, 4),
        "btc_price": round(btc_price, 2),
        "inflation": round(inflation, 6),
        "unemployment": round(unemployment, 6),
        "crypto_demand": round(crypto_demand, 4),
        "btc_volatility": round(volatility, 6),
        "seigniorage_bridge": round(final_macro.get("seigniorage_bridge", 0.0), 6),
        "crypto_buffers": round(final_macro.get("crypto_buffers", 0.0), 6),
    }
