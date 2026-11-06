# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from pydantic import BaseModel
from datetime import datetime

class Responder(BaseModel):
  id: str
  name: str
  role: str
  town: str
  lat: float
  lon: float
  verified: bool = False

class PatrolShift(BaseModel):
  id: str
  responder_id: str
  town: str
  lat: float
  lon: float
  radius_m: int = 2000
  status: str = "scheduled"
  starts_at: datetime
  ends_at: datetime

class Incident(BaseModel):
  id: str
  type: str
  town: str
  lat: float
  lon: float
  priority: int
  status: str = "open"
  assigned_to: str | None = None
  created_at: datetime
