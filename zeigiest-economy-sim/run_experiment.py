# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Run mixed economy experiment."""
from pathlib import Path
import tomllib
from core.engine import EngineConfig
from core.variables import ExperimentDesign, Variable
from domains.mixed_economy import simulate


def load_config(path: str):
    data = tomllib.loads(Path(path).read_text())
    variables = [Variable(**v) for v in data["variable"]]
    design = ExperimentDesign(variables=variables, method=data["experiment"]["method"], trials=data["experiment"]["trials"])
    config = EngineConfig(steps=data["experiment"]["steps"])
    return design, config


def main():
    design, config = load_config("configs/mixed_economy.toml")
    from core.experiments import run_experiment
    df = run_experiment(simulate, design, config, name="mixed_economy", out_dir="results")
    print(df[[c for c in df.columns if c not in {"trial_id","seed"}]].describe())


if __name__ == "__main__":
    main()
