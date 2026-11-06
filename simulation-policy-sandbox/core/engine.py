# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Core simulation engine: time-stepper, RNG, trial runner."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass, field
from typing import Callable, Any


@dataclass
class TrialResult:
    trial_id: int
    seed: int
    inputs: dict[str, Any]
    outputs: dict[str, Any]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class EngineConfig:
    steps: int = 100
    seed: int | None = None
    rng: np.random.Generator | None = None

    def __post_init__(self):
        if self.rng is None:
            s = self.seed if self.seed is not None else np.random.SeedSequence().entropy
            self.rng = np.random.default_rng(int(s))
            self.seed = int(self.rng.bit_generator.state["state"]["state"])


def run_trial(
    model: Callable[[dict, np.random.Generator, int], dict],
    inputs: dict[str, Any],
    config: EngineConfig,
    trial_id: int = 0,
) -> TrialResult:
    """Execute one simulation trial and return inputs/outputs."""
    local_rng = np.random.default_rng(config.rng.integers(0, 2**63))
    outputs = model(inputs, local_rng, config.steps)
    return TrialResult(
        trial_id=trial_id,
        seed=int(local_rng.bit_generator.state["state"]["state"]),
        inputs=inputs,
        outputs=outputs,
    )


def batch_run(
    model: Callable[[dict, np.random.Generator, int], dict],
    input_matrix: list[dict],
    config: EngineConfig,
) -> list[TrialResult]:
    """Run many trials and return full result list."""
    results = []
    for i, inputs in enumerate(input_matrix):
        results.append(run_trial(model, inputs, config, trial_id=i))
    return results
