# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Housing domain model: supply-demand dynamics with policy levers."""
from __future__ import annotations

import numpy as np


def simulate(inputs: dict, rng: np.random.Generator, steps: int) -> dict:
    supply = inputs.get("initial_supply", 100_000.0)
    demand = inputs.get("initial_demand", 95_000.0)
    construction_rate = inputs.get("construction_rate", 1.02)
    demand_growth = inputs.get("demand_growth", 1.01)
    rent_control = inputs.get("rent_control", 0.0)
    inclusionary_zoning = inputs.get("inclusionary_zoning", 0.0)
    vacancy_tax = inputs.get("vacancy_tax", 0.0)
    base_rent = inputs.get("base_rent", 1500.0)
    maintenance_decay = inputs.get("maintenance_decay", 0.995)

    rent = base_rent
    vacancies = 0.0
    total_rent_paid = 0.0
    unhoused = 0.0

    for _ in range(steps):
        demand = demand * demand_growth + rng.normal(0, demand * 0.01)
        supply = supply * construction_rate
        if rent_control > 0:
            rent = rent * 0.997 + base_rent * 0.003
        else:
            rent = rent * (1.0 + (demand - supply) / (supply + 1.0) * 0.02)

        if inclusionary_zoning > 0:
            supply = supply * (1.0 - inclusionary_zoning * 0.05)

        effective_supply = supply * (1.0 - rent_control * 0.1)
        vacancies = max(0.0, effective_supply - demand)
        if vacancy_tax > 0:
            supply = supply * (1.0 - vacancy_tax * 0.02)

        unhoused = max(0.0, demand - effective_supply)
        total_rent_paid += rent * demand

    return {
        "final_rent": round(rent, 2),
        "final_vacancies": round(vacancies, 2),
        "unhoused": round(unhoused, 2),
        "total_rent_paid": round(total_rent_paid, 2),
        "supply_demand_ratio": round(supply / demand if demand > 0 else 0.0, 4),
    }
