# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Active thermal control system for Mars base modules."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass


@dataclass
class ThermalControlSystem:
    heating_capacity: float = 0.3
    cooling_capacity: float = 0.3
    efficiency: float = 0.8
    internal_target_temp_c: float = 21.0

    def regulate(self, external_temp_c: float, retention: float, rng: np.random.Generator) -> dict:
        delta = external_temp_c - self.internal_target_temp_c
        if delta > 0:
            action = float(np.clip(delta * self.cooling_capacity * self.efficiency, 0.0, 1.0))
            mode = "cooling"
        else:
            action = float(np.clip(-delta * self.heating_capacity * self.efficiency, 0.0, 1.0))
            mode = "heating"

        effective_retention = float(np.clip(retention + action * 0.5, 0.0, 1.0))
        energy_cost = action * 0.1
        return {
            "mode": mode,
            "action": round(action, 4),
            "effective_retention": round(effective_retention, 4),
            "energy_cost": round(energy_cost, 4),
        }
