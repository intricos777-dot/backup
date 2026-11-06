# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Payroll router hardened to owner-only payout destinations."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from typing import Literal

router = APIRouter()

class Payout(BaseModel):
  id: str
  responder_id: str
  shift_id: str
  incident_id: str | None = None
  base_amount: float
  incident_bonus: float = 0.0
  subsidy_amount: float = 0.0
  provider: Literal["paypal", "stripe"]
  account_id: str | None = None
  email: str | None = None
  status: str = "pending"
  paid_at: datetime | None = None

DB: dict[str, Payout] = {}

@router.get("")
async def list_payouts():
  return {"items": list(DB.values())}

@router.post("")
async def create_payout(payout: Payout):
  from app.services.fund_routing import validate_payout
  try:
    validate_payout(payout.provider, payout.account_id, payout.email)
  except PermissionError as e:
    raise HTTPException(status_code=403, detail=str(e))
  DB[payout.id] = payout
  return payout
