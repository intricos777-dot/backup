# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Combine Mars deployment, clean plastics, and radiation sponge."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "clean-plastics-sim"))

from core.engine import EngineConfig
from core.variables import Variable, ExperimentDesign
from core.experiments import run_experiment
from domains.materials import simulate as materials_simulate
from src.well import TippiWell, recommended_well
from src.deployment import MarsWellConfig
from src.materials import simulate as radiation_simulate
import numpy as np


def run_mars_well_demo():
    well = TippiWell(diameter=6.0, depth=5.0, tilt_angle=0.55)
    mars = MarsWellConfig(base_diameter=6.0, base_depth=5.0, solar_irradiance_kwh_m2=5.9)
    inputs = {
        "base_polymer": 0.8,
        "porosity": 0.45,
        "membrane_thickness": 0.35,
        "channel_density": 0.55,
        "trigger_sensitivity": 0.15,
        "salinity": 0.25,
        "temperature": -20.0,
        "uv_exposure": 0.7,
        "microbial_presence": 0.05,
    }
    rng = np.random.default_rng(42)
    material = materials_simulate(inputs, rng, steps=48)
    env = mars.environment_penalty(rng)
    print("Well:", well.describe())
    print("Mars env:", mars.describe())
    print("Material:", material)
    print("Env penalty:", env)


def run_radiation_sponge_demo():
    inputs = {
        "mineral_fraction": 0.7,
        "alloy_density": 0.6,
        "porosity": 0.45,
        "surface_area_index": 0.8,
        "chemical_affinity": 0.7,
        "degradation_resistance": 0.8,
        "radiation_flux": 0.6,
        "temperature": 25.0,
    }
    rng = np.random.default_rng(7)
    outputs = radiation_simulate(inputs, rng, steps=50)
    print("Radiation sponge:", outputs)


if __name__ == "__main__":
    run_mars_well_demo()
    print("---")
    run_radiation_sponge_demo()
