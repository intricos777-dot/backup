# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timezone

from app.main import app

client = TestClient(app)


def make_incident(i, town="springfield", lat=40.0, lon=-74.0):
    return {
        "id": i, "type": "medical", "town": town, "lat": lat, "lon": lon,
        "priority": 1, "status": "open", "assigned_to": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def make_patrol(p, responder, town="springfield", lat=40.0, lon=-74.0, status="active"):
    return {
        "id": p, "responder_id": responder, "town": town, "lat": lat, "lon": lon,
        "radius_m": 2000, "status": status,
        "starts_at": datetime.now(timezone.utc).isoformat(),
        "ends_at": datetime.now(timezone.utc).isoformat(),
    }


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_responders_crud():
    responder = {
        "id": "r1", "name": "Amy", "role": "emt", "town": "springfield",
        "lat": 40.0, "lon": -74.0, "verified": True,
    }
    r = client.post("/responders", json=responder)
    assert r.status_code == 200
    assert r.json()["id"] == "r1"

    r = client.get("/responders")
    assert any(x["id"] == "r1" for x in r.json()["items"])

    r = client.get("/responders?town=springfield")
    assert len(r.json()["items"]) == 1

    r = client.get("/responders?town=nope")
    assert r.json()["items"] == []


def test_incidents_crud():
    r = client.post("/incidents", json=make_incident("i1"))
    assert r.status_code == 200
    r = client.get("/incidents")
    assert any(x["id"] == "i1" for x in r.json()["items"])


def test_patrols_crud():
    r = client.post("/patrols", json=make_patrol("p1", "r1"))
    assert r.status_code == 200
    r = client.get("/patrols?responder_id=r1")
    assert any(x["id"] == "p1" for x in r.json()["items"])


def test_dispatch_assigns_nearest_active_patrol():
    # Ensure clean state for this test
    client.post("/incidents", json=make_incident("disp1", town="baytown", lat=40.0, lon=-74.0))
    client.post("/patrols", json=make_patrol("dp1", "r2", town="baytown", lat=40.0001, lon=-74.0001))
    client.post("/patrols", json=make_patrol("dp2", "r3", town="baytown", lat=39.9999, lon=-74.0001))

    r = client.post("/dispatch", json={"incident_id": "disp1"})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "dispatched"
    # dp1 is nearest (lat 40.0001)
    assert body["patrol_id"] == "dp1"
    assert body["responder_id"] == "r2"


def test_dispatch_404_unknown_incident():
    r = client.post("/dispatch", json={"incident_id": "does-not-exist"})
    assert r.status_code == 404


def test_dispatch_no_patrol_available():
    client.post("/incidents", json=make_incident("lonely", town="nowhere", lat=0.0, lon=0.0))
    r = client.post("/dispatch", json={"incident_id": "lonely"})
    assert r.status_code == 200
    assert r.json()["status"] == "open"
    assert r.json()["patrol_id"] is None
