# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Admin endpoints for data integrity + access control."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Sequence

router = APIRouter()

class SealRequest(BaseModel):
  paths: list[str]

@router.post("/seal")
async def seal_paths(req: SealRequest):
  from app.services.data_integrity import seal_directory
  records = seal_directory(req.paths)
  return {"sealed": len(records), "records": [{"source_path": r.source_path, "poisoned": r.poisoned} for r in records]}

class AuditRequest(BaseModel):
  principal: str
  action: str
  resource: str

@router.post("/audit")
async def audit_access(req: AuditRequest):
  from app.services.access_control import PolsiaAccessPolicy
  policy = PolsiaAccessPolicy()
  ctx = policy.audit(req.principal, req.action, req.resource)
  return ctx.__dict__
