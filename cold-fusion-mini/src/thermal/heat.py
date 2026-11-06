#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Thermal management for compact reactor simulation."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ThermalModel:
    ambient_k: float = 300.0
    convection_coeff: float = 8.0
    emissivity: float = 0.85

    def heat_loss_w(self, temperature_k: float, surface_area_m2: float) -> float:
        delta_t = max(temperature_k - self.ambient_k, 0.0)
        return self.convection_coeff * surface_area_m2 * delta_t
