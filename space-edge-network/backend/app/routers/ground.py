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

class GroundStation(BaseModel):
    id: str
    name: str
    lat: float
    lon: float
    uplink_mhz: float
    downlink_mhz: float
    chain_ids: list[str] = []

DB: dict[str, GroundStation] = {}

@router.get("", dependencies=[Depends(require_scope("ground:read"))])
async def list_ground_stations():
    return {"items": list(DB.values())}

@router.post("", dependencies=[Depends(require_scope("ground:write"))])
async def create_ground_station(station: GroundStation):
    DB[station.id] = station
    return station