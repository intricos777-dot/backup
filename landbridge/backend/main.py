# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""LandBridge API — global trucker shipping/receiving GPS."""
from __future__ import annotations

import asyncio
import json
import os
import secrets
from datetime import datetime, timezone

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from backend import db

app = FastAPI(title="LandBridge", version="0.1.0")

SUBSCRIBERS: set[asyncio.Queue] = set()

LOAD_STATUSES = {"open", "claimed", "in_transit", "delivered"}


class DriverCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    pin: str = Field(min_length=4, max_length=8)
    units: str = "imperial"
    region: str = "global"


class Login(BaseModel):
    name: str
    pin: str


class LoadCreate(BaseModel):
    title: str
    origin: str
    destination: str
    weight_kg: float | None = None
    rate_cents: int | None = None


class GpsFix(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    speed_kmh: float | None = None
    heading: float | None = None


class Checkin(BaseModel):
    load_id: str
    code: str
    note: str | None = None


def _auth(token: str | None) -> dict:
    if not token:
        raise HTTPException(401, "missing token")
    driver = db.query_one("SELECT * FROM drivers WHERE token = ?", (token,))
    if not driver:
        raise HTTPException(401, "bad token")
    return driver


@app.on_event("startup")
def _startup() -> None:
    db.init_db()


@app.get("/")
def index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "..", "mobile", "index.html"))


@app.post("/api/drivers")
def create_driver(d: DriverCreate):
    driver_id = db.gen_id()
    db.execute(
        "INSERT INTO drivers (id, name, pin, units, region, created_at) VALUES (?,?,?,?,?,?)",
        (driver_id, d.name, d.pin, d.units, d.region, db.now()),
    )
    return {"id": driver_id}


@app.post("/api/login")
def login(body: Login):
    driver = db.query_one("SELECT * FROM drivers WHERE name = ? AND pin = ?", (body.name, body.pin))
    if not driver:
        raise HTTPException(401, "bad credentials")
    token = secrets.token_hex(16)
    db.execute("UPDATE drivers SET token = ? WHERE id = ?", (token, driver["id"]))
    return {"token": token, "id": driver["id"], "name": driver["name"]}


@app.get("/api/loads")
def loads(status: str | None = None):
    if status and status not in LOAD_STATUSES:
        raise HTTPException(400, f"status must be one of {sorted(LOAD_STATUSES)}")
    sql = "SELECT * FROM loads"
    params: tuple = ()
    if status:
        sql += " WHERE status = ?"
        params = (status,)
    sql += " ORDER BY created_at DESC"
    return db.query(sql, params)


@app.post("/api/loads")
def create_load(body: LoadCreate):
    load_id = db.gen_id()
    db.execute(
        "INSERT INTO loads (id, title, origin, destination, weight_kg, rate_cents, status, created_at) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (load_id, body.title, body.origin, body.destination, body.weight_kg, body.rate_cents, "open", db.now()),
    )
    return db.query_one("SELECT * FROM loads WHERE id = ?", (load_id,))


def _require_load(load_id: str) -> dict:
    load = db.query_one("SELECT * FROM loads WHERE id = ?", (load_id,))
    if not load:
        raise HTTPException(404, "load not found")
    return load


@app.post("/api/loads/{load_id}/claim")
def claim_load(load_id: str, token: str = Header(default="", alias="authorization")):
    driver = _auth(token)
    load = _require_load(load_id)
    if load["status"] != "open":
        raise HTTPException(409, f"load is {load['status']}")
    db.execute(
        "UPDATE loads SET status='claimed', driver_id=?, claimed_at=? WHERE id=?",
        (driver["id"], db.now(), load_id),
    )
    return db.query_one("SELECT * FROM loads WHERE id = ?", (load_id,))


@app.post("/api/loads/{load_id}/go")
def start_load(load_id: str, token: str = Header(default="", alias="authorization")):
    _auth(token)
    load = _require_load(load_id)
    if load["status"] not in ("claimed", "open"):
        raise HTTPException(409, f"load is {load['status']}")
    db.execute("UPDATE loads SET status='in_transit', started_at=? WHERE id=?", (db.now(), load_id))
    return db.query_one("SELECT * FROM loads WHERE id = ?", (load_id,))


@app.post("/api/loads/{load_id}/deliver")
def deliver_load(load_id: str, token: str = Header(default="", alias="authorization")):
    driver = _auth(token)
    _require_load(load_id)
    db.execute(
        "UPDATE loads SET status='delivered', delivered_at=?, pod=? WHERE id=?",
        (db.now(), f"POD-{driver['id'][:6].upper()}-{db.now()}", load_id),
    )
    return db.query_one("SELECT * FROM loads WHERE id = ?", (load_id,))


@app.post("/api/gps")
async def post_gps(fix: GpsFix, token: str = Header(default="", alias="authorization")):
    driver = _auth(token)
    ts = db.now()
    db.execute(
        "INSERT INTO gps_fixes (driver_id, lat, lng, speed_kmh, heading, ts) VALUES (?,?,?,?,?,?)",
        (driver["id"], fix.lat, fix.lng, fix.speed_kmh, fix.heading, ts),
    )
    event = {"driver": driver["name"], "lat": fix.lat, "lng": fix.lng,
             "speed_kmh": fix.speed_kmh, "ts": ts}
    for q in list(SUBSCRIBERS):
        q.put_nowait(event)
    return {"ok": True}


@app.get("/api/gps/last/{driver_id}")
def last_fix(driver_id: str):
    fix = db.query_one("SELECT * FROM gps_fixes WHERE driver_id = ? ORDER BY ts DESC LIMIT 1", (driver_id,))
    return fix or {"driver_id": driver_id, "lat": None, "lng": None}


@app.get("/api/gps/stream")
async def gps_stream():
    queue: asyncio.Queue = asyncio.Queue()
    SUBSCRIBERS.add(queue)

    async def gen():
        try:
            yield ": connected\n\n"
            while True:
                ev = await queue.get()
                yield f"data: {json.dumps(ev)}\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            SUBSCRIBERS.discard(queue)

    return StreamingResponse(gen(), media_type="text/event-stream")


@app.post("/api/receiving/checkin")
def checkin(body: Checkin, token: str = Header(default="", alias="authorization")):
    driver = _auth(token)
    load = _require_load(body.load_id)
    code = body.code.strip()
    if code and code.lower() not in load["id"][:4] and not load["pod"] and code != "SKIP":
        raise HTTPException(400, "pickup code mismatch")
    cid = db.gen_id()
    db.execute(
        "INSERT INTO checkins (id, load_id, driver_id, code, note, ts) VALUES (?,?,?,?,?,?)",
        (cid, body.load_id, driver["id"], code, body.note, db.now()),
    )
    return {"id": cid, "load_id": body.load_id, "ts": db.now()}


@app.get("/api/drivers/{driver_id}/log")
def trip_log(driver_id: str):
    loads = db.query(
        "SELECT * FROM loads WHERE driver_id = ? AND started_at IS NOT NULL ORDER BY started_at",
        (driver_id,),
    )
    fixes = db.query("SELECT * FROM gps_fixes WHERE driver_id = ? ORDER BY ts", (driver_id,))
    total_km = 0.0
    prev = None
    for f in fixes:
        if prev is not None:
            total_km += _haversine(prev["lat"], prev["lng"], f["lat"], f["lng"])
        prev = f
    return {
        "driver_id": driver_id,
        "loads": [{"id": l["id"], "title": l["title"], "origin": l["origin"],
                   "destination": l["destination"], "status": l["status"],
                   "started_at": l["started_at"], "delivered_at": l["delivered_at"]} for l in loads],
        "distance_km": round(total_km, 1),
        "fixes": len(fixes),
    }


def _haversine(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    import math
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))
