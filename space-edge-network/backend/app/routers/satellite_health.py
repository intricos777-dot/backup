# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Literal

from ..auth import require_scope, TokenData
from satellite.maintenance import SatelliteMaintenanceWrapper, SubsystemReading, SatelliteHealthStatus

router = APIRouter()

DB: dict[str, SatelliteMaintenanceWrapper] = {}

class SubsystemIn(BaseModel):
    name: str
    ok: bool
    detail: str = ""

@router.get("/{satellite_id}", dependencies=[Depends(require_scope("health:read"))])
async def get_satellite_health(satellite_id: str):
    mw = DB.get(satellite_id)
    if not mw:
        return {"error": "unknown satellite"}, 404
    h = mw.health
    return {
        "satellite_id": h.satellite_id,
        "status": h.status.value,
        "recovery_attempts": h.recovery_attempts,
        "recovery_log": h.recovery_log,
        "last_check": h.last_check.isoformat(),
        "subsystems": {k: {"ok": v.ok, "detail": v.detail} for k,v in h.subsystems.items()},
    }

@router.post("/{satellite_id}/check", dependencies=[Depends(require_scope("health:write"))])
async def check_satellite(satellite_id: str, subsystems: list[SubsystemIn]):
    mw = DB.setdefault(satellite_id, SatelliteMaintenanceWrapper(satellite_id))
    converted = [SubsystemReading(s.name, s.ok, s.detail) for s in subsystems]
    h = mw.check(converted)
    return {
        "satellite_id": h.satellite_id,
        "status": h.status.value,
        "recovery_attempts": h.recovery_attempts,
        "recovery_log": h.recovery_log,
        "last_check": h.last_check.isoformat(),
        "failed": [k for k,v in h.subsystems.items() if not v.ok],
    }