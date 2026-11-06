# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Full Mars base architecture: interconnected modules."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass, field
from typing import Any


@dataclass
class MarsBase:
    modules: list[Any] = field(default_factory=list)
    radiation_sponge: Any | None = None
    external_temperature_schedule: list[float] | None = None

    def add_module(self, module: Any) -> None:
        self.modules.append(module)

    def set_radiation_sponge(self, sponge: Any) -> None:
        self.radiation_sponge = sponge

    def simulate(self, rng: np.random.Generator, steps: int = 120) -> dict:
        if not self.external_temperature_schedule:
            # Generate Mars diurnal + dust-storm-driven temp swings
            base = -60.0
            diurnal_amp = 70.0
            storm_events = int(rng.binomial(steps, 0.15))
            schedule = []
            for t in range(steps):
                diurnal = diurnal_amp * np.sin(2 * np.pi * t / 24.0)
                storm_dip = -20.0 if t < storm_events and rng.random() < 0.3 else 0.0
                schedule.append(float(np.clip(base + diurnal + storm_dip + rng.normal(0, 3), -120, 20)))
            self.external_temperature_schedule = schedule

        history = []
        for t in range(steps):
            ext_temp = self.external_temperature_schedule[t]
            module_retention = []
            module_pressure = []
            for m in self.modules:
                module_retention.append(m.thermal_retention(ext_temp))
                module_pressure.append(m.pressure_integrity())

            avg_retention = float(np.mean(module_retention))
            avg_pressure = float(np.mean(module_pressure))

            radiation_dose = 0.5
            if self.radiation_sponge:
                radiation_dose = float(np.clip(0.5 * (1.0 - getattr(self.radiation_sponge, "absorption_capacity", 0.0)), 0.0, 1.0))

            history.append({
                "step": t,
                "external_temp_c": round(ext_temp, 2),
                "avg_thermal_retention": round(avg_retention, 4),
                "avg_pressure_integrity": round(avg_pressure, 4),
                "radiation_dose": round(radiation_dose, 6),
            })

        return {"history": history, **self._aggregate(history)}

    def _aggregate(self, history: list[dict]) -> dict:
        if not history:
            return {}
        keys = [k for k in history[0].keys() if k != "step"]
        return {k: round(float(np.mean([h.get(k, 0.0) for h in history])), 6) for k in keys}
