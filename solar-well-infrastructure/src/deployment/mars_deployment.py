# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Mars and arid-climate deployment config for resizable solar wells."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import numpy as np


@dataclass
class MarsWellConfig:
    base_diameter: float = 3.0
    base_depth: float = 4.0
    dust_storm_probability: float = 0.15
    diurnal_temperature_range: float = 80.0  # C
    atmospheric_pressure: float = 0.006  # bar
    solar_irradiance_kwh_m2: float = 5.9  # avg diurnal Mars surface
    permafrost_moisture: float = 0.2
    regolith_radiation_absorb_material: str | None = None

    def environment_penalty(self, rng: np.random.Generator) -> dict:
        dust_hours = float(np.clip(rng.binomial(1, self.dust_storm_probability), 0, 1))
        irradiance_factor = float(np.clip(1.0 - 0.4 * dust_hours, 0.3, 1.0))
        thermal_loss = float(np.clip(self.diurnal_temperature_range / 200.0, 0.0, 0.5))
        return {
            "dust_hours": dust_hours,
            "irradiance_factor": irradiance_factor,
            "thermal_loss_factor": thermal_loss,
            "effective_irradiance_kwh_m2": float(self.solar_irradiance_kwh_m2 * irradiance_factor),
        }

    def apply_material(self, material: Any) -> None:
        self.regolith_radiation_absorb_material = getattr(material, "id", None)

    def describe(self) -> dict:
        return {
            "base_diameter_m": round(self.base_diameter, 2),
            "base_depth_m": round(self.base_depth, 2),
            "dust_storm_probability": round(self.dust_storm_probability, 3),
            "effective_irradiance_kwh_m2": round(self.solar_irradiance_kwh_m2, 2),
            "radiation_absorb_material": self.regolith_radiation_absorb_material,
        }
