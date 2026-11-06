# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Base agent class + utility distributions."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Agent:
    id: int
    kind: str
    state: dict[str, Any] = field(default_factory=dict)

    def step(self, macro: dict[str, Any], rng: np.random.Generator) -> None:
        raise NotImplementedError


def clip_normal(rng: np.random.Generator, loc: float, scale: float, low: float, high: float) -> float:
    return float(np.clip(rng.normal(loc, scale), low, high))
