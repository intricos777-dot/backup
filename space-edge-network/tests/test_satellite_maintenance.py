# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from satellite.maintenance import SatelliteMaintenanceWrapper, SubsystemReading, SatelliteHealthStatus

class TestSatelliteMaintenance(unittest.TestCase):
  def test_active(self):
    mw = SatelliteMaintenanceWrapper("s1")
    h = mw.check([SubsystemReading("power", True), SubsystemReading("comms", True), SubsystemReading("thermal", True)])
    self.assertEqual(h.status, SatelliteHealthStatus.ACTIVE)

  def test_degraded_recovery(self):
    mw = SatelliteMaintenanceWrapper("s1")
    h = mw.check([SubsystemReading("power", True), SubsystemReading("comms", False), SubsystemReading("thermal", True)])
    self.assertEqual(h.status, SatelliteHealthStatus.DEGRADED)
    self.assertTrue(any("reboot_radio_and_reconnect" in x for x in h.recovery_log))

  def test_defunct(self):
    mw = SatelliteMaintenanceWrapper("s1")
    h = mw.check([SubsystemReading("power", False), SubsystemReading("comms", False), SubsystemReading("thermal", False)])
    self.assertEqual(h.status, SatelliteHealthStatus.DEFUNCT)

if __name__ == "__main__":
  unittest.main()
