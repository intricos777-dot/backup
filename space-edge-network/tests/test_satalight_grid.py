# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from satellite.grid import SatalightGrid
from satellite.telemetry import TelemetrySample

class TestSatalightGrid(unittest.TestCase):
  def test_grid_health_flow(self):
    grid = SatalightGrid()
    sat = grid.register_satellite("s1")
    drone = grid.register_drone("d1")
    sample = TelemetrySample(satellite_id="s1", battery=0.9, temperature=25.0, signal=0.8, cpu=0.3)
    health = grid.inspect_satellite("s1", sample.to_subsystem_readings())
    self.assertEqual(health.status.value, "active")
    drone_health = grid.check_drone("d1", [])
    self.assertEqual(drone_health.status.value, "nominal")
    mission = grid.dispatch_maintenance("d1", "s1")
    self.assertEqual(mission.satellite_id, "s1")
    summary = grid.grid_health()
    self.assertEqual(summary["missions"], 1)

if __name__ == "__main__":
  unittest.main()
