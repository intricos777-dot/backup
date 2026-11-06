# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime
from typing import Literal

router = APIRouter()

class SubsidyClaim(BaseModel):
  id: str
  program: str
  jurisdiction: str
  amount: float
  status: Literal["draft","submitted","approved","rejected","paid"] = "draft"
  period_start: datetime
  period_end: datetime
  receipt_url: str | None = None

DB: dict[str, SubsidyClaim] = {}

@router.get("")
async def list_subsidies(status: str | None = None):
  items = list(DB.values())
  if status:
    items = [s for s in items if s.status == status]
  return {"items": items}

@router.post("")
async def create_subsidy(claim: SubsidyClaim):
  DB[claim.id] = claim
  return claim
