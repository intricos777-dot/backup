# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_responder_and_incident_flow():
    r = client.post("/responders", json={"name": "Test", "lat": 1.0, "lon": 1.0})
    assert r.status_code == 200
    resp = r.json()
    assert resp["id"] == "resp-1"

    r = client.post("/shifts/start", params={"responder_id": "resp-1"})
    assert r.status_code == 200

    r = client.post("/incidents", json={"lat": 1.001, "lon": 1.001, "description": "smoke"})
    assert r.status_code == 200
    body = r.json()
    assert body["assigned_responder_id"] == "resp-1"
