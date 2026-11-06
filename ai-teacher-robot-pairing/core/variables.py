# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Parameter definitions, distributions, and sweep generation."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from typing import Any


@dataclass
class Variable:
    name: str
    low: float
    high: float
    distribution: str = "uniform"
    loc: float | None = None
    scale: float | None = None

    def sample(self, rng: np.random.Generator, size: int = 1) -> np.ndarray:
        if self.distribution == "uniform":
            return rng.uniform(self.low, self.high, size=size)
        if self.distribution == "normal":
            loc = self.loc if self.loc is not None else (self.low + self.high) / 2
            scale = self.scale if self.scale is not None else (self.high - self.low) / 4
            vals = rng.normal(loc, scale, size=size)
            return np.clip(vals, self.low, self.high)
        raise ValueError(self.distribution)

    def variable_names(self) -> list[str]:
        return [self.name]


@dataclass
class ExperimentDesign:
    variables: list[Variable]
    method: str = "monte_carlo"
    trials: int = 1000

    def generate(self, rng: np.random.Generator) -> list[dict[str, float]]:
        samples = {v.name: v.sample(rng, size=self.trials) for v in self.variables}
        return [dict(zip(samples, vals)) for vals in zip(*samples.values())]

    def variable_names(self) -> list[str]:
        return [v.name for v in self.variables]
