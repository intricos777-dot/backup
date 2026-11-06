# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from satellite.orbit import OrbitMaintenance
from satellite.payload import PayloadMaintenance

class TestOrbitPayload(unittest.TestCase):
  def test_orbit_decay(self):
    om = OrbitMaintenance(400.0, 51.6)
    res = om.decay_compensation(1.0)
    self.assertIn("decay_m", res)
    self.assertLess(om.altitude_km, 400.0)

  def test_orbit_attitude(self):
    om = OrbitMaintenance(400.0, 51.6)
    res = om.attitude_trim(0.2)
    self.assertIn("correction_deg", res)

  def test_payload_safe_and_reboot(self):
    pm = PayloadMaintenance("p1")
    self.assertEqual(pm.safe_state()["mode"], "safe")
    self.assertEqual(pm.reboot()["mode"], "nominal")

if __name__ == "__main__":
  unittest.main()
