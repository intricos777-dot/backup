# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from drone.maintenance import DroneMaintenanceWrapper, ComponentReading, DroneHealthStatus

class TestDroneMaintenance(unittest.TestCase):
  def test_nominal(self):
    mw = DroneMaintenanceWrapper("d1")
    h = mw.check([ComponentReading("battery", 12.4, "V", low=10.0, high=13.5), ComponentReading("motor", 1.0, "", low=0.0, high=2.0)])
    self.assertEqual(h.status, DroneHealthStatus.NOMINAL)

  def test_self_healing_recovery(self):
    mw = DroneMaintenanceWrapper("d1")
    for _ in range(3):
      h = mw.check([ComponentReading("battery", 9.5, "V", low=10.0, high=13.5), ComponentReading("motor", 1.0)])
    self.assertEqual(h.status, DroneHealthStatus.DEGRADED)
    self.assertIn("throttle_power_save_mode", h.auto_actions)

  def test_wrap_runtime_fault(self):
    mw = DroneMaintenanceWrapper("d1")
    @mw.wrap
    def bad():
      raise RuntimeError("motor jam")
    with self.assertRaises(RuntimeError):
      bad()
    self.assertEqual(mw.health.status, DroneHealthStatus.FAULT)

if __name__ == "__main__":
  unittest.main()
