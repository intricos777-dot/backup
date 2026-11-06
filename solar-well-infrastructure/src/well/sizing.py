# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Resizeable solar well sizing helper."""
from __future__ import annotations

import math


def recommended_well(daily_water_liters: float, solar_irradiance_kwh_m2: float = 5.5) -> dict:
    # rough sizing based on demand and solar yield
    reservoir = max(50.0, daily_water_liters)
    diameter = 2 * math.sqrt(reservoir / (math.pi * 3.0))
    depth = max(1.5, reservoir / (math.pi * (diameter / 2.0) ** 2))
    panel_area = max(4.0, reservoir * 0.1)
    return {
        "recommended_diameter_m": round(float(diameter), 2),
        "recommended_depth_m": round(float(depth), 2),
        "recommended_panel_area_m2": round(float(panel_area), 2),
        "estimated_reservoir_m3": round(float(reservoir), 2),
    }
