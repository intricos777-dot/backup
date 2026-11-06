#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""LandBridge API smoke tests."""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8790"


def post(path: str, body: dict, token: str | None = None) -> dict:
    req = urllib.request.Request(
        BASE + path, data=json.dumps(body).encode(),
        headers={"content-type": "application/json", **({"authorization": token} if token else {})},
        method="POST")
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read())


def get(path: str, token: str | None = None) -> dict:
    req = urllib.request.Request(BASE + path, headers={"authorization": token or ""})
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read())


def main() -> int:
    driver = post("/api/drivers", {"name": "tester", "pin": "1234"})
    assert driver["id"]
    token = post("/api/login", {"name": "tester", "pin": "1234"})["token"]
    assert token

    load = post("/api/loads", {"title": "greens", "origin": "Porto", "destination": "Berlin", "weight_kg": 1200})
    assert load["status"] == "open"

    claimed = post(f"/api/loads/{load['id']}/claim", {}, token)
    assert claimed["status"] == "claimed"
    post(f"/api/loads/{load['id']}/go", {}, token)
    delivered = post(f"/api/loads/{load['id']}/deliver", {}, token)
    assert delivered["status"] == "delivered" and delivered["pod"]

    post("/api/gps", {"lat": 41.15, "lng": -8.61, "speed_kmh": 88.0}, token)
    last = get(f"/api/gps/last/{driver['id']}")
    assert last["lat"] == 41.15

    checkin = post("/api/receiving/checkin", {"load_id": load["id"], "code": "SKIP", "note": "gate 4"}, token)
    assert checkin["load_id"] == load["id"]

    log = get(f"/api/drivers/{driver['id']}/log")
    assert len(log["loads"]) == 1 and log["loads"][0]["status"] == "delivered"

    print("landbridge smoke tests pass")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--with-server":
        proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "backend.main:app", "--port", "8790"],
            cwd=str(Path(__file__).resolve().parents[1]))
        try:
            for _ in range(30):
                try:
                    urllib.request.urlopen(BASE + "/api/loads", timeout=2)
                    break
                except Exception:
                    time.sleep(0.5)
            raise SystemExit(main())
        finally:
            proc.terminate()
    raise SystemExit(main())
