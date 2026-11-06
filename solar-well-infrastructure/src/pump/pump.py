#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Well and pump system for off-grid infrastructure."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Well:
    depth_m: float
    static_level_m: float
    diameter_m: float = 0.15

    def pump_head_m(self, tank_elevation_m: float, friction_loss_m: float = 2.0) -> float:
        return self.depth_m - self.static_level_m + tank_elevation_m + friction_loss_m


@dataclass
class Pump:
    rated_power_w: float
    rated_flow_lpm: float
    head_m: float

    def actual_flow(self, head_m: float) -> float:
        """Simple quadratic affinity law approximation."""
        if head_m <= 0:
            return self.rated_flow_lpm
        ratio = self.head_m / head_m
        return self.rated_flow_lpm * max(0.0, ratio**0.5)

    def energy_per_liter(self, head_m: float) -> float:
        """Approximate Wh/L for lifting water."""
        flow = self.actual_flow(head_m)
        if flow <= 0:
            return float("inf")
        return self.rated_power_w / flow
