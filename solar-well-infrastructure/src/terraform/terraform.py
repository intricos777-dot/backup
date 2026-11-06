# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Mars terraforming simulation: atmospheric buildup + surface seeding."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from typing import Any


@dataclass
class TerraformConfig:
    years: int = 500
    initial_pressure_pa: float = 610.0
    initial_temperature_c: float = -60.0
    target_pressure_pa: float = 101_325.0
    target_temperature_c: float = 15.0
    greenhouse_emission_rate: float = 0.12  # pa/year from factories/gases
    orbital_mirror_factor: float = 0.0  # 0..1
    seeding_rate: float = 0.015  # fraction of surface covered per year
    seed_efficiency: float = 0.4
    loss_rate: float = 0.0005  # atmospheric escape per year
    co2_sublimation_trigger_temp_c: float = -20.0
    albedo_change_per_coverage: float = -0.02  # darker surface absorbs more
    moisture_cycle_enabled: bool = False
    water_vapor_greenhouse_factor: float = 0.3


@dataclass
class TerraformState:
    pressure_pa: float
    temperature_c: float
    surface_coverage: float
    year: int = 0
    liquid_water_possible: bool = False
    rain_events: int = 0


class MarsTerraformer:
    def __init__(self, config: TerraformConfig):
        self.config = config
        self.state = TerraformState(
            pressure_pa=config.initial_pressure_pa,
            temperature_c=config.initial_temperature_c,
            surface_coverage=0.0,
        )
        self.history: list[dict] = []
        self.moisture_reservoir: float = 0.0  # kg/m2 proxy

    def step(self, rng: np.random.Generator) -> dict:
        c = self.config
        s = self.state

        # 1) Atmospheric buildup
        added = c.greenhouse_emission_rate * (1 + c.orbital_mirror_factor * 2)
        s.pressure_pa = max(s.pressure_pa + added - s.pressure_pa * c.loss_rate, 0.0)

        # 2) Temperature from greenhouse + albedo feedback + water vapor if moist
        pressure_factor = min(s.pressure_pa / c.target_pressure_pa, 1.0)
        co2_release = 1.0 if s.temperature_c > c.co2_sublimation_trigger_temp_c else 0.0
        albedo_effect = s.surface_coverage * c.albedo_change_per_coverage
        water_vapor_effect = 0.0
        if c.moisture_cycle_enabled and s.liquid_water_possible:
            water_vapor_effect = c.water_vapor_greenhouse_factor * 0.1 * (self.moisture_reservoir / 100.0)
        s.temperature_c += 0.08 * added + 0.25 * pressure_factor + 0.12 * c.orbital_mirror_factor + 0.5 * co2_release + albedo_effect + water_vapor_effect
        s.temperature_c += rng.normal(0, 0.3)
        s.temperature_c = float(np.clip(s.temperature_c, -120.0, 80.0))

        # 3) Seeding
        s.surface_coverage = min(s.surface_coverage + c.seeding_rate * c.seed_efficiency * (0.5 + pressure_factor), 1.0)

        # 4) Moisture cycle once habitable
        if c.moisture_cycle_enabled and s.liquid_water_possible:
            evap = 0.01 * max(0.0, s.temperature_c)
            precip = 0.008 * s.temperature_c * (s.pressure_pa / 100_000.0)
            self.moisture_reservoir = max(0.0, self.moisture_reservoir + evap - precip)
            if rng.random() < 0.3 * precip:
                s.rain_events += 1

        # 5) Rain check
        s.liquid_water_possible = s.temperature_c > 0.0 and s.pressure_pa > 611.0
        if s.liquid_water_possible and not c.moisture_cycle_enabled:
            prob = 0.05 * pressure_factor * (s.temperature_c / c.target_temperature_c)
            if rng.random() < prob:
                s.rain_events += 1

        s.year += 1
        record = {
            "year": s.year,
            "pressure_pa": round(s.pressure_pa, 2),
            "temperature_c": round(s.temperature_c, 2),
            "surface_coverage": round(s.surface_coverage, 4),
            "liquid_water_possible": s.liquid_water_possible,
            "rain_events": s.rain_events,
        }
        self.history.append(record)
        return record

    def run(self, rng: np.random.Generator) -> dict:
        for _ in range(self.config.years):
            self.step(rng)
        return self.summary()

    def summary(self) -> dict:
        if not self.history:
            return {}
        keys = [k for k in self.history[0].keys() if k not in {"year", "liquid_water_possible"}]
        agg = {k: round(float(np.mean([h[k] for h in self.history])), 6) for k in keys}
        agg["final_year"] = self.state.year
        agg["final_pressure_pa"] = round(self.state.pressure_pa, 2)
        agg["final_temperature_c"] = round(self.state.temperature_c, 2)
        agg["final_surface_coverage"] = round(self.state.surface_coverage, 4)
        agg["total_rain_events"] = self.state.rain_events
        agg["liquid_water_possible"] = self.state.liquid_water_possible
        return agg
