# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Tippi-style resizable solar well structure."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass


@dataclass
class TippiWell:
    diameter: float = 2.0  # meters, resizable
    depth: float = 3.0
    wall_thickness: float = 0.05
    solar_panel_area: float = 4.0  # m²
    tilt_angle: float = 0.5  # radians
    material_id: str = "formulation_A"
    reservoir_volume: float | None = None

    def __post_init__(self):
        if self.reservoir_volume is None:
            self.reservoir_volume = self._calc_volume()

    def _calc_volume(self) -> float:
        r = self.diameter / 2.0
        return float(np.pi * r * r * self.depth)

    def resize(self, new_diameter: float, new_depth: float | None = None) -> None:
        self.diameter = float(np.clip(new_diameter, 0.5, 20.0))
        self.depth = float(np.clip(new_depth if new_depth is not None else self.depth, 0.5, 20.0))
        self.solar_panel_area = float(np.clip(self.diameter ** 2, 1.0, 400.0))
        self.reservoir_volume = self._calc_volume()

    def describe(self) -> dict:
        return {
            "diameter_m": round(self.diameter, 2),
            "depth_m": round(self.depth, 2),
            "reservoir_volume_m3": round(self.reservoir_volume, 2),
            "solar_panel_area_m2": round(self.solar_panel_area, 2),
            "tilt_angle_rad": round(self.tilt_angle, 3),
            "material_id": self.material_id,
        }
