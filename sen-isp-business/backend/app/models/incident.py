# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from pydantic import BaseModel
from datetime import datetime
from typing import Literal

class Incident(BaseModel):
  id: str
  title: str
  severity: Literal["critical", "major", "minor", "info"]
  status: Literal["open", "investigating", "monitoring", "resolved"]
  assigned_to: str | None = None
  created_at: datetime = datetime.utcnow()
  resolved_at: datetime | None = None
