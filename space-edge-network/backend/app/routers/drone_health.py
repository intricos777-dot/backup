# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Literal
from datetime import datetime, timezone

from ..auth import require_scope, TokenData
from drone.maintenance import DroneMaintenanceWrapper, ComponentReading, DroneHealthStatus

router = APIRouter()

DB: dict[str, DroneMaintenanceWrapper] = {}

class ComponentIn(BaseModel):
    name: str
    value: float
    unit: str = ""
    low: float | None = None
    high: float | None = None

@router.get("/{drone_id}", dependencies=[Depends(require_scope("health:read"))])
async def get_drone_health(drone_id: str):
    mw = DB.get(drone_id)
    if not mw:
        raise HTTPException(status_code=404, detail="Unknown drone")
    h = mw.health
    return {
        "drone_id": h.drone_id,
        "status": h.status.value,
        "faults": h.faults,
        "auto_actions": h.auto_actions,
        "last_check": h.last_check.isoformat(),
        "components": {k: {"value": v.value, "unit": v.unit, "low": v.low, "high": v.high} for k,v in h.components.items()},
    }

@router.post("/{drone_id}/check", dependencies=[Depends(require_scope("health:write"))])
async def check_drone(drone_id: str, readings: list[ComponentIn]):
    mw = DB.setdefault(drone_id, DroneMaintenanceWrapper(drone_id))
    converted = [ComponentReading(r.name, r.value, r.unit, r.low, r.high) for r in readings]
    h = mw.check(converted)
    return {
        "drone_id": h.drone_id,
        "status": h.status.value,
        "faults": h.faults,
        "auto_actions": h.auto_actions,
        "last_check": h.last_check.isoformat(),
    }