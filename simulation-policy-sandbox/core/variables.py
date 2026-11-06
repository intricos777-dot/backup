# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Parameter definitions, distributions, and sweep generation."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from typing import Callable, Any


@dataclass
class Variable:
    name: str
    low: float
    high: float
    distribution: str = "uniform"  # uniform | normal | lognormal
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
        if self.distribution == "lognormal":
            loc = self.loc if self.loc is not None else np.log((self.low + self.high) / 2)
            scale = self.scale if self.scale is not None else 0.5
            vals = rng.lognormal(loc, scale, size=size)
            return np.clip(vals, self.low, self.high)
        raise ValueError(f"Unknown distribution: {self.distribution}")

    def describe(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "distribution": self.distribution,
            "low": self.low,
            "high": self.high,
        }


@dataclass
class ExperimentDesign:
    variables: list[Variable]
    method: str = "monte_carlo"  # monte_carlo | grid | sobol
    trials: int = 1000

    def generate(self, rng: np.random.Generator) -> list[dict[str, float]]:
        if self.method == "monte_carlo":
            samples = {v.name: v.sample(rng, size=self.trials) for v in self.variables}
            return [dict(zip(samples, vals)) for vals in zip(*samples.values())]
        if self.method == "grid":
            grids = [np.linspace(v.low, v.high, int(self.trials ** (1 / len(self.variables)))) for v in self.variables]
            mesh = np.meshgrid(*grids, indexing="ij")
            return [dict(zip((v.name for v in self.variables), vals)) for vals in zip(*(m.ravel() for m in mesh))]
        raise ValueError(f"Unknown method: {self.method}")

    def variable_names(self) -> list[str]:
        return [v.name for v in self.variables]
