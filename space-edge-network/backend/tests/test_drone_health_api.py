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

def test_drone_health_check():
  r = client.post("/v1/drone-health/d1/check", json=[{"name":"battery","value":12.4,"unit":"V","low":10.0,"high":13.5}])
  assert r.status_code == 200
  body = r.json()
  assert body["status"] == "nominal"

def test_satellite_health_check():
  r = client.post("/v1/satellite-health/s1/check", json=[{"name":"power","ok":True},{"name":"comms","ok":False}])
  assert r.status_code == 200
  body = r.json()
  assert body["status"] == "degraded"
  assert any("reboot_radio_and_reconnect" in x for x in body["recovery_log"])

def test_grid_telemetry():
  r = client.post("/v1/grid/telemetry", json={"satellite_id":"s1","battery":0.9,"temperature":25.0,"signal":0.8})
  assert r.status_code == 200
  assert r.json()["status"] == "active"
