# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime
from typing import Literal

router = APIRouter()

class Incident(BaseModel):
  id: str
  type: str
  town: str
  county: str
  state: str
  lat: float
  lon: float
  priority: int
  status: Literal["open","dispatched","resolved","cancelled"] = "open"
  assigned_to: str | None = None
  subsidy_case: bool = False
  created_at: datetime

DB: dict[str, Incident] = {}

@router.get("")
async def list_incidents(state: str | None = None, town: str | None = None):
  items = list(DB.values())
  if state:
    items = [i for i in items if i.state == state]
  if town:
    items = [i for i in items if i.town == town]
  return {"items": items}

@router.post("")
async def create_incident(incident: Incident):
  DB[incident.id] = incident
  return incident
