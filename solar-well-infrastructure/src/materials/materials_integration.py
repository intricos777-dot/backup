# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Integrate clean plastics material properties with solar well design."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from typing import Any


@dataclass
class MaterialFormulation:
    id: str
    base_polymer: float = 0.5
    porosity: float = 0.3
    membrane_thickness: float = 0.5
    channel_density: float = 0.4
    trigger_sensitivity: float = 0.3
    thermal_retention: float | None = None
    osmotic_flux: float | None = None
    water_generated_liters: float | None = None
    integrity: float | None = None
    biodegradation_fraction: float | None = None

    def apply_to_well(self, well: Any) -> dict:
        well.material_id = self.id
        return {
            "material_id": self.id,
            "thermal_retention": self.thermal_retention,
            "osmotic_flux": self.osmotic_flux,
            "water_generated_liters": self.water_generated_liters,
            "integrity": self.integrity,
            "biodegradation_fraction": self.biodegradation_fraction,
        }

    @classmethod
    def from_sim_output(cls, id: str, outputs: dict) -> "MaterialFormulation":
        return cls(
            id=id,
            thermal_retention=outputs.get("thermal_retention"),
            osmotic_flux=outputs.get("osmotic_flux"),
            water_generated_liters=outputs.get("water_generated_liters"),
            integrity=outputs.get("integrity"),
            biodegradation_fraction=outputs.get("biodegradation_fraction"),
        )
