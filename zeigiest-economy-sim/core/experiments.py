# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Run experiments from configs and persist results."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable
import pandas as pd
from core.engine import EngineConfig, batch_run
from core.variables import ExperimentDesign


def run_experiment(
    model: Callable[[dict, np.random.Generator, int], dict],
    design: ExperimentDesign,
    config: EngineConfig,
    name: str = "experiment",
    out_dir: str | Path = "results",
) -> pd.DataFrame:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rng = config.rng
    input_matrix = design.generate(rng)
    results = batch_run(model, input_matrix, config)
    rows = []
    for r in results:
        flat = {**r.inputs, "trial_id": r.trial_id, "seed": r.seed}
        for k, v in r.outputs.items():
            if k != "history":
                flat[k] = v
        rows.append(flat)

    df = pd.DataFrame(rows)
    df.to_csv(out / f"{name}.csv", index=False)
    (out / f"{name}_summary.json").write_text(json.dumps({
        str(k): {
            "mean": float(df[k].mean()),
            "std": float(df[k].std()),
            "min": float(df[k].min()),
            "max": float(df[k].max()),
        }
        for k in df.columns if k not in {"trial_id", "seed"}
    }, indent=2))
    print(f"[{name}] {len(results)} trials -> {out / f'{name}.csv'}")
    return df
