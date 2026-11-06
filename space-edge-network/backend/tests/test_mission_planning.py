# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import unittest
from datetime import datetime, timezone
from app.routers.satellites import Satellite
from app.routers.drones import Drone
from app.routers.missions import Mission
from app.services.telemetry import health_status

class TestSpaceOps(unittest.TestCase):
    def test_satellite_chain_assignment(self):
        sat = Satellite(id="s1", name="bird-1", status="defunct", orbit_type="LEO", inclination_deg=51.6, altitude_km=400.0, chain_id="chain-a")
        self.assertEqual(sat.chain_id, "chain-a")

    def test_drone_servicing_readiness(self):
        drone = Drone(id="d1", name="fixer-1", type="servicing", status="docked", home_station="alpha", range_km=120.0, payload_kg=50.0)
        self.assertEqual(drone.status, "docked")
        self.assertEqual(drone.payload_kg, 50.0)

    def test_telemetry_health(self):
        sat = Satellite(id="s2", name="bird-2", status="active", orbit_type="LEO", inclination_deg=53.0, altitude_km=500.0, health={"bus": "nominal", "payload": "nominal"})
        self.assertEqual(health_status(sat)["bus"], "nominal")

if __name__ == "__main__":
    unittest.main()
