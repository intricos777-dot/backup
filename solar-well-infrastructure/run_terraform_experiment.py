# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Run terraform experiment with local imports."""
from __future__ import annotations

from pathlib import Path
import sys
import tomllib

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "clean-plastics-sim"))

import numpy as np
from core.engine import EngineConfig
from core.variables import Variable, ExperimentDesign
from core.experiments import run_experiment
from src.terraform import MarsTerraformer, TerraformConfig


def load_config(path: str):
    data = tomllib.loads(Path(path).read_text())
    variables = [Variable(**v) for v in data["variable"]]
    design = ExperimentDesign(variables=variables, method=data["experiment"]["method"], trials=data["experiment"]["trials"])
    return design


def model_wrapper(inputs: dict, rng: np.random.Generator, steps: int) -> dict:
    config = TerraformConfig(
        years=steps,
        greenhouse_emission_rate=inputs.get("greenhouse_emission_rate", 0.02),
        orbital_mirror_factor=inputs.get("orbital_mirror_factor", 0.0),
        seeding_rate=inputs.get("seeding_rate", 0.01),
        seed_efficiency=inputs.get("seed_efficiency", 0.3),
        loss_rate=inputs.get("loss_rate", 0.001),
        moisture_cycle_enabled=True,
    )
    sim = MarsTerraformer(config)
    result = sim.run(rng)
    return result


def main():
    design = load_config("configs/terraform.toml")
    config = EngineConfig(steps=300, seed=42)
    df = run_experiment(model_wrapper, design, config, name="mars_terraform")
    print(df[[c for c in df.columns if c not in {"trial_id","seed"}]].describe())


if __name__ == "__main__":
    main()
