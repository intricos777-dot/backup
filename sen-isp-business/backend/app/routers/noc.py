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
  title: str
  severity: Literal["critical", "major", "minor", "info"]
  status: Literal["open", "investigating", "monitoring", "resolved"]
  assigned_to: str | None = None
  created_at: datetime = datetime.utcnow()
  resolved_at: datetime | None = None

DB: dict[str, Incident] = {}

@router.get("")
async def list_incidents():
  return {"items": list(DB.values())}

@router.post("")
async def create_incident(incident: Incident):
  DB[incident.id] = incident
  return incident

@router.patch("/{incident_id}/resolve")
async def resolve_incident(incident_id: str):
  inc = DB.get(incident_id)
  if not inc:
    return {"error": "not found"}
  inc.status = "resolved"
  inc.resolved_at = datetime.utcnow()
  return inc
