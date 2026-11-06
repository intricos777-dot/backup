# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime
from typing import Literal

router = APIRouter()

class PatrolShift(BaseModel):
  id: str
  responder_id: str
  town: str
  county: str
  state: str
  lat: float
  lon: float
  radius_m: int = 2000
  status: Literal["scheduled","active","completed","cancelled"] = "scheduled"
  starts_at: datetime
  ends_at: datetime
  subsidy_eligible: bool = False

DB: dict[str, PatrolShift] = {}

@router.get("")
async def list_patrols(responder_id: str | None = None, state: str | None = None):
  items = list(DB.values())
  if responder_id:
    items = [p for p in items if p.responder_id == responder_id]
  if state:
    items = [p for p in items if p.state == state]
  return {"items": items}

@router.post("")
async def create_patrol(patrol: PatrolShift):
  DB[patrol.id] = patrol
  return patrol
