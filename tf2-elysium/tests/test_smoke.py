#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Smoke test: game data + difficulties present.

The dream launcher (tools/tf2_dream.py) was removed 2026-10-01, so the
launcher-boot and Sheldon-limit tests that drove it went with it. What remains
covers the data those tests depended on, which is still in the repo.
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

def test_difficulties_present() -> None:
    diff = json.loads((REPO / "Content" / "Data" / "Difficulties.json").read_text())
    assert "casual" in diff["profiles"] and "legend" in diff["profiles"]
    assert diff["profiles"]["casual"]["player"]["health"] == 150
    assert diff["profiles"]["legend"]["player"]["health"] == 100

def test_sheldon_data_present() -> None:
    npcs = json.loads((REPO / "Content" / "Data" / "TF2_NPCs.json").read_text())
    sheldon = next(n for n in npcs if n["name"] == "Sheldon")
    assert "I like turtles" in sheldon["quotes"]

if __name__ == "__main__":
    test_difficulties_present()
    test_sheldon_data_present()
    print("tf2-elysium smoke tests pass")