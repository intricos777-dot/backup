# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class Responder(BaseModel):
  id: str
  name: str
  role: str
  town: str
  lat: float
  lon: float
  verified: bool = False

DB: dict[str, Responder] = {}

@router.get("")
async def list_responders(town: str | None = None):
  items = list(DB.values())
  if town:
    items = [r for r in items if r.town == town]
  return {"items": items}

@router.post("")
async def create_responder(responder: Responder):
  DB[responder.id] = responder
  return responder
