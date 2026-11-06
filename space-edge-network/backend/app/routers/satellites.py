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

class Satellite(BaseModel):
    id: str
    name: str
    status: Literal["defunct","reactivated","active","decommissioned"]
    orbit_type: str
    inclination_deg: float
    altitude_km: float
    chain_id: str | None = None
    last_seen: datetime | None = None
    health: dict[str, str] = {}

DB: dict[str, Satellite] = {}

@router.get("", dependencies=[Depends(require_scope("satellites:read"))])
async def list_satellites(chain_id: str | None = None, status: str | None = None):
    items = list(DB.values())
    if chain_id:
        items = [s for s in items if s.chain_id == chain_id]
    if status:
        items = [s for s in items if s.status == status]
    return {"items": items}

@router.post("", dependencies=[Depends(require_scope("satellites:write"))])
async def create_satellite(sat: Satellite):
    DB[sat.id] = sat
    return sat