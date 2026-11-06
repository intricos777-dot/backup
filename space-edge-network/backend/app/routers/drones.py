# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Literal
from datetime import datetime

from ..auth import require_scope, TokenData

router = APIRouter()

class Drone(BaseModel):
    id: str
    name: str
    type: Literal["servicing","inspection","transport"]
    status: Literal["docked","airborne","mission","maintenance"]
    home_station: str
    range_km: float
    payload_kg: float
    current_lat: float | None = None
    current_lon: float | None = None

DB: dict[str, Drone] = {}

@router.get("", dependencies=[Depends(require_scope("drones:read"))])
async def list_drones(status: str | None = None):
    items = list(DB.values())
    if status:
        items = [d for d in items if d.status == status]
    return {"items": items}

@router.post("", dependencies=[Depends(require_scope("drones:write"))])
async def create_drone(drone: Drone):
    DB[drone.id] = drone
    return drone