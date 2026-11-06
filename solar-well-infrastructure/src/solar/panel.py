#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Solar panel array model for infrastructure projects."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class SolarPanel:
    peak_watts: float
    efficiency: float = 0.18
    area_m2: Optional[float] = None

    def irradiance_to_power(self, irradiance_w_per_m2: float) -> float:
        """Convert solar irradiance to electrical power output."""
        effective_area = self.area_m2 or (self.peak_watts / 1000.0 / self.efficiency)
        return irradiance_w_per_m2 * effective_area * self.efficiency


@dataclass
class SolarArray:
    panels: list[SolarPanel]
    controller_efficiency: float = 0.95
    inverter_efficiency: float = 0.96

    def daily_estimate(self, peak_irradiance_hours: float) -> float:
        """Estimate daily Wh from peak sun hours."""
        total_peak = sum(p.peak_watts for p in self.panels)
        return (
            total_peak
            * peak_irradiance_hours
            * self.controller_efficiency
            * self.inverter_efficiency
        )
