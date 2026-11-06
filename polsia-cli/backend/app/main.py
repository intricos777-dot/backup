# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

app = FastAPI(title="Polsia Emergency Response", version="0.1.0")

class Responder(BaseModel):
    id: Optional[str] = None
    name: str
    lat: float
    lon: float
    certified: bool = True
    available: bool = True
    rate_cents: int = 2500

class PatrolShift(BaseModel):
    id: Optional[str] = None
    responder_id: str
    start: datetime
    end: Optional[datetime] = None
    incident_count: int = 0
    paid_cents: int = 0

class Incident(BaseModel):
    id: Optional[str] = None
    lat: float
    lon: float
    description: str
    priority: int = 3
    assigned_responder_id: Optional[str] = None

responders: List[Responder] = []
shifts: List[PatrolShift] = []
incidents: List[Incident] = []

@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat() + "Z"}

@app.post("/responders")
def register_responder(r: Responder):
    r.id = f"resp-{len(responders)+1}"
    responders.append(r)
    return r

@app.get("/responders")
def list_responders():
    return responders

@app.post("/shifts/start")
def start_shift(responder_id: str):
    responder = next((x for x in responders if x.id == responder_id), None)
    if not responder:
        return {"error": "responder not found"}, 404
    shift = PatrolShift(responder_id=responder_id, start=datetime.utcnow())
    shift.id = f"shift-{len(shifts)+1}"
    shifts.append(shift)
    return shift

@app.post("/incidents")
def create_incident(inc: Incident):
    inc.id = f"inc-{len(incidents)+1}"
    best = None
    best_dist = None
    for r in responders:
        if not r.available:
            continue
        d = ((r.lat - inc.lat)**2 + (r.lon - inc.lon)**2)**0.5
        if best is None or d < best_dist:
            best = r
            best_dist = d
    if best:
        inc.assigned_responder_id = best.id
        best.available = False
    incidents.append(inc)
    return inc

@app.get("/incidents")
def list_incidents():
    return incidents
