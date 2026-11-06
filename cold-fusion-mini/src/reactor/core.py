#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Reactor core model for compact fusion simulation."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ReactorConfig:
    name: str
    core_radius_m: float = 0.05
    core_length_m: float = 0.10
    fuel_load_g: float = 2.0
    max_temperature_k: float = 1200.0
    max_pressure_pa: float = 5e6
    cooling_max_w: float = 500.0


@dataclass
class ReactorState:
    temperature_k: float = 300.0
    pressure_pa: float = 101325.0
    neutron_flux_n_cm2_s: float = 0.0
    power_output_w: float = 0.0
    running: bool = False
    fault_flags: list[str] = field(default_factory=list)

    def record_fault(self, flag: str) -> None:
        if flag not in self.fault_flags:
            self.fault_flags.append(flag)


@dataclass
class MiniReactor:
    config: ReactorConfig
    state: ReactorState = field(default_factory=ReactorState)

    def startup(self) -> None:
        if self.state.fault_flags:
            return
        self.state.running = True
        self.state.temperature_k = 350.0
        self.state.pressure_pa = 102000.0
        self.state.power_output_w = 12.0

    def shutdown(self) -> None:
        self.state.running = False
        self.state.power_output_w = 0.0
        self.state.neutron_flux_n_cm2_s = 0.0
