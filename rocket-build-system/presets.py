#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Preset rocket builders."""
import json
from typing import Dict
from rocket_builder import Rocket, Part, test_rocket

PRESETS = {
    "falcon9": {
        "name": "Falcon 9 Preset",
        "parts": [
            Part("Merlin 1D", "engine", mass_kg=470, thrust_n=845_000, cost_musd=1.0, reliability=0.95),
            Part("Carbon body", "body", mass_kg=500, thrust_n=0, cost_musd=0.5, reliability=0.98),
            Part("Helix tank", "tank", mass_kg=300, thrust_n=0, cost_musd=0.4, reliability=0.97),
            Part("GNC avionics", "avionics", mass_kg=50, thrust_n=0, cost_musd=0.8, reliability=0.99),
        ],
    },
    "starship": {
        "name": "Starship Preset",
        "parts": [
            Part("Raptor", "engine", mass_kg=1500, thrust_n=2_300_000, cost_musd=2.0, reliability=0.92),
            Part("Stainless body", "body", mass_kg=900, thrust_n=0, cost_musd=0.3, reliability=0.96),
            Part("Helix tank", "tank", mass_kg=300, thrust_n=0, cost_musd=0.4, reliability=0.97),
            Part("GNC avionics", "avionics", mass_kg=50, thrust_n=0, cost_musd=0.8, reliability=0.99),
        ],
    },
}

def build_preset(name: str) -> Dict:
    preset = PRESETS[name]
    rocket = Rocket(**preset)
    result = test_rocket(rocket)
    return {**rocket.to_dict(), **result}

if __name__ == "__main__":
    import sys
    name = sys.argv[1] if len(sys.argv) > 1 else "falcon9"
    print(json.dumps(build_preset(name), indent=2))
