# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

class Responder(BaseModel):
  id: str
  full_name: str
  role: str
  town: str
  county: str
  state: str
  lat: float
  lon: float
  certifications: list[str] = []
  verified: bool = False
  hired_remotely: bool = False
  created_at: datetime

DB: dict[str, Responder] = {}

@router.get("")
async def list_responders(state: str | None = None, town: str | None = None):
  items = list(DB.values())
  if state:
    items = [r for r in items if r.state == state]
  if town:
    items = [r for r in items if r.town == town]
  return {"items": items}

@router.post("")
async def create_responder(responder: Responder):
  DB[responder.id] = responder
  return responder
