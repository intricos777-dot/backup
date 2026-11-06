# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Mars terraforming demo with seeding drones + aerosols + rain."""
from __future__ import annotations

from src.terraform import MarsTerraformer, TerraformConfig, SeedingDrone, AtmosphericSeeder, RainEvent
import numpy as np


def main():
    rng = np.random.default_rng(42)
    config = TerraformConfig(
        years=200,
        greenhouse_emission_rate=0.35,
        orbital_mirror_factor=0.9,
        seeding_rate=0.025,
        seed_efficiency=0.5,
        loss_rate=0.0002,
        moisture_cycle_enabled=True,
        water_vapor_greenhouse_factor=0.5,
    )
    sim = MarsTerraformer(config)
    agents = [
        SeedingDrone(id=0, kind="seeding_drone", state={"count": 10.0, "efficiency": 0.5, "area": 50.0}),
        AtmosphericSeeder(id=1, kind="atmospheric_seeder", state={"count": 5.0, "aerosol_lifespan": 0.9, "ccn_output": 0.7}),
        RainEvent(id=2, kind="rain_event", state={}),
    ]
    for _ in range(config.years):
        macro = {
            "surface_coverage": sim.state.surface_coverage,
            "temperature_c": sim.state.temperature_c,
            "pressure_pa": sim.state.pressure_pa,
            "moisture_reservoir": sim.moisture_reservoir,
            "aerosol_density": 0.0,
            "rain_events": 0,
        }
        for agent in agents:
            agent.step(macro, rng)
        sim.state.surface_coverage = max(sim.state.surface_coverage, macro.get("surface_coverage", sim.state.surface_coverage))
        sim.moisture_reservoir = macro.get("moisture_reservoir", sim.moisture_reservoir)
        sim.state.rain_events += macro.get("rain_events", 0)
        sim.step(rng)

    summary = sim.summary()
    print("Terraform summary:", summary)
    print("Sample history:")
    for entry in sim.history[::40]:
        print(entry)
    print("Agent-driven rain events:", sim.state.rain_events)


if __name__ == "__main__":
    main()
