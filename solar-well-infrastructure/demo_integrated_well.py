# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Demo: combined clean plastics + resizable solar well."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "clean-plastics-sim"))

from core.engine import EngineConfig
from core.variables import Variable, ExperimentDesign
from core.experiments import run_experiment
from domains.materials import simulate as materials_simulate
from src.well import TippiWell, recommended_well

well = TippiWell(diameter=3.0, depth=4.0, tilt_angle=0.6)
print("Base well:", well.describe())
well.resize(6.0, 5.0)
print("Resized well:", well.describe())
print("Recommendation:", recommended_well(500))

# Show that materials config is an input to well operation
inputs = {
    "base_polymer": 0.7,
    "porosity": 0.5,
    "membrane_thickness": 0.4,
    "channel_density": 0.6,
    "trigger_sensitivity": 0.2,
    "salinity": 0.3,
    "temperature": 27.0,
    "uv_exposure": 0.4,
    "microbial_presence": 0.1,
}
material = materials_simulate(inputs, EngineConfig(steps=24).rng or __import__("numpy").random.default_rng(0), steps=24)
print("Material outputs:", material)
