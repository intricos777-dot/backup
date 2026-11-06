#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Plasma boundary and coupling model for simulation."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PlasmaBoundary:
    temperature_k: float = 300.0
    density_n_cm3: float = 1e10
    coupling_factor: float = 0.01

    def update(self, core_temp_k: float, power_w: float) -> None:
        self.temperature_k = core_temp_k
        self.density_n_cm3 = 1e10 + power_w * 1.2e7
