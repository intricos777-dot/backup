#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Simplified simulation loop for reactor model."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Simulation:
    reactor: object
    thermal: object
    safety: object
    dt_s: float = 0.1
    duration_s: float = 10.0
    steps: int = 100

    def run(self) -> list[dict]:
        state = self.reactor.state
        history = []
        for _ in range(self.steps):
            flags = self.safety.evaluate(state.temperature_k, state.pressure_pa)
            if flags:
                self.safety.emergency_shutdown(self.reactor)
            record = {
                "running": state.running,
                "temperature_k": state.temperature_k,
                "pressure_pa": state.pressure_pa,
                "power_w": state.power_output_w,
                "faults": list(state.fault_flags),
            }
            history.append(record)
        return history
