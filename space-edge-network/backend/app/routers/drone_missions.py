# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Sequence
from datetime import datetime, timezone

from ..auth import require_scope, TokenData
from drone.mission import MissionAutomation, MissionPlan
from drone.flight import Waypoint
from drone.maintenance import ComponentReading

router = APIRouter()
automation = MissionAutomation()

class WaypointIn(BaseModel):
    lat: float
    lon: float
    alt: float

class MissionIn(BaseModel):
    mission_id: str
    drone_id: str
    satellite_id: str | None = None
    waypoints: list[WaypointIn] = []
    readings: list[dict] = []

@router.post("/run", dependencies=[Depends(require_scope("missions:write"))])
async def run_mission(mission: MissionIn):
    plan = MissionPlan(
        mission_id=mission.mission_id,
        drone_id=mission.drone_id,
        satellite_id=mission.satellite_id,
        waypoints=[Waypoint(w.lat, w.lon, w.alt) for w in mission.waypoints],
    )
    reg = automation.register(plan)
    readings = [ComponentReading(r.get("name",""), float(r.get("value",0)), r.get("unit",""), r.get("low"), r.get("high")) for r in mission.readings]
    result = automation.run(plan, readings)
    return {"register": reg, "result": result}