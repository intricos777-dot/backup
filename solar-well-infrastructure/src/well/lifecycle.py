# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Solar well lifecycle: clean plastics + radiation sponge as operational parameters."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from typing import Any


@dataclass
class WellLifecycle:
    well: Any
    material_formulation: Any | None = None
    radiation_shield: Any | None = None
    deployment: Any | None = None
    step: int = 0

    def set_material(self, formulation: Any) -> None:
        self.material_formulation = formulation
        if hasattr(self.well, "material_id"):
            self.well.material_id = getattr(formulation, "id", "unknown")

    def set_radiation_shield(self, shield: Any) -> None:
        self.radiation_shield = shield

    def set_deployment(self, deployment: Any) -> None:
        self.deployment = deployment

    def step_once(self, rng: np.random.Generator) -> dict:
        self.step += 1
        material_effect = {}
        if self.material_formulation:
            integrity = getattr(self.material_formulation, "integrity", 1.0)
            thermal_retention = getattr(self.material_formulation, "thermal_retention", 0.5)
            osmotic_flux = getattr(self.material_formulation, "osmotic_flux", 0.0)
            water_liters = getattr(self.material_formulation, "water_generated_liters", 0.0)
            bio_fraction = getattr(self.material_formulation, "biodegradation_fraction", 0.0)
            nontoxic = getattr(self.material_formulation, "nontoxic_leach", 0.0)

            if self.deployment:
                env = self.deployment.environment_penalty(rng)
                effective_water = water_liters * env.get("irradiance_factor", 1.0)
                thermal_loss = env.get("thermal_loss_factor", 0.0)
                effective_thermal = float(np.clip(thermal_retention - thermal_loss * 0.2, 0.0, 1.0))
            else:
                effective_water = water_liters
                effective_thermal = thermal_retention

            material_effect = {
                "step": self.step,
                "effective_thermal_retention": round(effective_thermal, 4),
                "effective_osmotic_flux": round(osmotic_flux, 4),
                "effective_water_liters": round(effective_water, 4),
                "material_integrity": round(integrity, 4),
                "biodegradation_fraction": round(bio_fraction, 4),
                "nontoxic_leach": round(nontoxic, 6),
            }

        radiation_effect = {}
        if self.radiation_shield:
            radiation_effect = {
                "absorption_capacity": round(getattr(self.radiation_shield, "absorption_capacity", 0.0), 4),
                "retained_dose": round(getattr(self.radiation_shield, "retained_dose", 0.0), 6),
                "reemission": round(getattr(self.radiation_shield, "reemission", 0.0), 6),
            }

        return {**material_effect, **radiation_effect}

    def full_simulation(self, rng: np.random.Generator, steps: int) -> dict:
        history = []
        for _ in range(steps):
            history.append(self.step_once(rng))
        return {"history": history, **self._aggregate(history)}

    def _aggregate(self, history: list[dict]) -> dict:
        if not history:
            return {}
        keys = [k for k in history[0].keys() if k != "step"]
        return {k: round(float(np.mean([h.get(k, 0.0) for h in history])), 6) for k in keys}
