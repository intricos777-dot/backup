# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Base experiment runner with Monte Carlo + Sobol sensitivity support."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable
import pandas as pd
from .engine import EngineConfig, batch_run
from .variables import ExperimentDesign
from .analysis import summarize, rank_policies


def run_experiment(
    model: Callable[[dict, np.random.Generator, int], dict],
    design: ExperimentDesign,
    config: EngineConfig,
    name: str = "experiment",
    out_dir: str | Path = "results",
) -> pd.DataFrame:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    rng = config.rng or np.random.default_rng(config.seed or 42)
    input_matrix = design.generate(rng)

    results = batch_run(model, input_matrix, config)

    rows = []
    for r in results:
        row = {**r.inputs, **r.outputs, "trial_id": r.trial_id, "seed": r.seed}
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(out / f"{name}.csv", index=False)
    (out / f"{name}_summary.json").write_text(json.dumps({
        metric: summarize(results, metric).__dict__
        for metric in df.columns if metric not in {"trial_id", "seed"} and metric not in design.variable_names()
    }, indent=2))

    print(f"[{name}] {len(results)} trials -> {out / f'{name}.csv'}")
    return df


def sensitivity_sobol(model, design, config, n_samples=256):
    """Stub: integrate SALib later."""
    raise NotImplementedError("Sobol sensitivity requires SALib integration.")
