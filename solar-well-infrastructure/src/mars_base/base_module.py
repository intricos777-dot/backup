# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Mars base architecture: airtight, thermal-extreme habitat."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from typing import Any


@dataclass
class MarsBaseModule:
    length: float = 10.0
    diameter: float = 4.0
    wall_thickness: float = 0.3
    insulation_r: float = 15.0  # R-value proxy
    airtightness: float = 0.95  # 0..1
    radiation_shield_thickness: float = 0.2
    thermal_mass: float = 0.5
    pressurization: float = 1.0  # 0..1

    def volume(self) -> float:
        return float(np.pi * (self.diameter / 2.0) ** 2 * self.length)

    def surface_area(self) -> float:
        return float(np.pi * self.diameter * self.length + 2 * np.pi * (self.diameter / 2.0) ** 2)

    def thermal_retention(self, external_temp_c: float, internal_temp_c: float = 21.0) -> float:
        delta = abs(external_temp_c - internal_temp_c)
        # Exponential-style retention: high R-values strongly reduce heat flux
        flux = float(np.exp(-delta / max(self.insulation_r, 1.0)))
        retention = float(np.clip(flux + self.thermal_mass * 0.15, 0.0, 1.0))
        return retention

    def pressure_integrity(self) -> float:
        return float(np.clip(self.airtightness * self.wall_thickness * 5.0 + self.pressurization * 0.2, 0.0, 1.0))

    def describe(self) -> dict:
        return {
            "length_m": round(self.length, 2),
            "diameter_m": round(self.diameter, 2),
            "volume_m3": round(self.volume(), 2),
            "surface_area_m2": round(self.surface_area(), 2),
            "thermal_retention_estimate": round(self.thermal_retention(-60.0), 4),
            "pressure_integrity": round(self.pressure_integrity(), 4),
        }
