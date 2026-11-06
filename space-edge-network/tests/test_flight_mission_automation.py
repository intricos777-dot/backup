# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from drone.flight import FlightWrapper, FlightPlan, Waypoint
from drone.mission import MissionAutomation, MissionPlan
from drone.maintenance import ComponentReading

class TestFlightMissionAutomation(unittest.TestCase):
  def test_flight_plan(self):
    fw = FlightWrapper("d1")
    plan = FlightPlan(drone_id="d1", waypoints=[Waypoint(0.0,0.0,100.0), Waypoint(0.01,0.01,100.0)], speed_mps=10.0)
    out = fw.execute(plan)
    self.assertEqual(out["status"], "completed")
    self.assertGreater(out["est_distance_km"], 0.0)

  def test_mission_automation(self):
    auto = MissionAutomation()
    plan = MissionPlan(mission_id="m1", drone_id="d1", satellite_id="s1", waypoints=[Waypoint(0.0,0.0,100.0)])
    reg = auto.register(plan)
    self.assertEqual(reg["status"], "registered")
    result = auto.run(plan, [ComponentReading("battery", 12.4, "V", low=10.0, high=13.5)])
    self.assertEqual(result["status"], "completed")
    self.assertIn("flight", result)
