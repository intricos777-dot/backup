# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from drone.maintenance import DroneMaintenanceWrapper, ComponentReading, DroneHealthStatus
from satellite.maintenance import SatelliteMaintenanceWrapper, SubsystemReading, SatelliteHealthStatus
from drone.debug_wrapper import DroneDebugWrapper
from satellite.debug_wrapper import SatelliteDebugWrapper
from drone.circuit_breaker import CircuitBreaker
from satellite.circuit_breaker import CircuitBreaker as SatCB

class TestDroneDebugWrapper(unittest.TestCase):
  def test_trace_logging(self):
    dbg = DroneDebugWrapper("d1")
    dbg.log("start")
    dbg.log("success")
    self.assertEqual(len(dbg.recent(10)), 2)
    self.assertEqual(dbg.recent(1)[0]["event"], "success")

  def test_trace_method_success_and_error(self):
    dbg = DroneDebugWrapper("d1")
    @dbg.trace_method
    def ok(): return 1
    self.assertEqual(ok(), 1)
    @dbg.trace_method
    def bad(): raise ValueError("x")
    with self.assertRaises(ValueError):
      bad()
    self.assertTrue(any(x["event"] == "error" for x in dbg.recent()))

class TestSatelliteDebugWrapper(unittest.TestCase):
  def test_trace(self):
    dbg = SatelliteDebugWrapper("s1")
    dbg.log("check")
    self.assertEqual(dbg.recent(1)[0]["satellite_id"], "s1")

class TestCircuitBreaker(unittest.TestCase):
  def test_drone_cb(self):
    cb = CircuitBreaker(failure_threshold=2, recovery_timeout_s=1)
    self.assertTrue(cb.allow())
    cb.record_failure()
    self.assertTrue(cb.allow())
    cb.record_failure()
    self.assertFalse(cb.allow())
    cb.record_success()
    self.assertTrue(cb.allow())

  def test_satellite_cb(self):
    cb = SatCB(failure_threshold=2, recovery_timeout_s=1)
    self.assertTrue(cb.allow())
    cb.record_failure()
    cb.record_failure()
    self.assertFalse(cb.allow())

if __name__ == "__main__":
  unittest.main()
