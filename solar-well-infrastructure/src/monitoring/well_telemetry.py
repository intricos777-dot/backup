#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Well monitoring for infrastructure projects."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class WellTelemetry:
    well_id: str
    depth_m: float
    static_level_m: float
    temperature_c: Optional[float] = None
    ph: Optional[float] = None
    tds_ppm: Optional[float] = None
    flow_lpm: Optional[float] = None
    pump_running: bool = False
