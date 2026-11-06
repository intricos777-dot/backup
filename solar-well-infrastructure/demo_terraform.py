# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Mars terraforming demo: most plausible aggressive seeding + aerosol scenario."""
from __future__ import annotations

from src.terraform import MarsTerraformer, TerraformConfig
import numpy as np


def main():
    rng = np.random.default_rng(42)
    config = TerraformConfig(
        years=2000,
        greenhouse_emission_rate=0.6,
        orbital_mirror_factor=0.95,
        seeding_rate=0.03,
        seed_efficiency=0.6,
        loss_rate=0.0001,
        moisture_cycle_enabled=True,
        water_vapor_greenhouse_factor=0.7,
    )
    sim = MarsTerraformer(config)
    summary = sim.run(rng)
    print("Terraform summary after 2000 years:", summary)
    print("First rain:", next((h for h in sim.history if h["rain_events"] > 0), None))
    print("Liquid water first possible:", next((h for h in sim.history if h["liquid_water_possible"]), None))


if __name__ == "__main__":
    main()
