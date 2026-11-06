# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from datetime import datetime
from typing import Literal

from ..auth import require_scope, TokenData

router = APIRouter()

class Mission(BaseModel):
    id: str
    drone_id: str
    satellite_id: str | None = None
    type: Literal["repair","inspect","relay","ferry"]
    priority: int
    status: Literal["planned","active","completed","failed"] = "planned"
    assigned_station: str | None = None
    eta: datetime | None = None
    notes: str = ""

DB: dict[str, Mission] = {}

@router.get("", dependencies=[Depends(require_scope("missions:read"))])
async def list_missions(drone_id: str | None = None):
    items = list(DB.values())
    if drone_id:
        items = [m for m in items if m.drone_id == drone_id]
    return {"items": items}

@router.post("", dependencies=[Depends(require_scope("missions:write"))])
async def create_mission(mission: Mission):
    DB[mission.id] = mission
    return mission