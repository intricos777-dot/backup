# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_run_mission_api():
  payload = {
    "mission_id": "m1",
    "drone_id": "d1",
    "satellite_id": "s1",
    "waypoints": [{"lat": 1.0, "lon": 1.0, "alt": 100.0}, {"lat": 1.01, "lon": 1.01, "alt": 100.0}],
    "readings": [{"name":"battery","value":12.4,"unit":"V","low":10.0,"high":13.5}],
  }
  r = client.post("/v1/drone-missions/run", json=payload)
  assert r.status_code == 200
  body = r.json()
  assert body["register"]["status"] == "registered"
  assert body["result"]["status"] == "completed"
