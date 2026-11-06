#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Safety controller for compact reactor simulation."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SafetyController:
    max_temperature_k: float = 1200.0
    max_pressure_pa: float = 5e6
    emergency_active: bool = False

    def evaluate(self, temperature_k: float, pressure_pa: float) -> list[str]:
        flags = []
        if temperature_k >= self.max_temperature_k:
            flags.append("OVER_TEMP")
        if pressure_pa >= self.max_pressure_pa:
            flags.append("OVER_PRESSURE")
        if flags:
            self.emergency_active = True
        return flags

    def emergency_shutdown(self, reactor) -> None:
        reactor.shutdown()
        self.emergency_active = True
