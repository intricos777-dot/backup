# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import pytest
from app.services.dispatch import find_nearest
from app.models.schemas import PatrolShift, Incident
from datetime import datetime, timezone

def test_nearest_active_patrol():
  incident = Incident(id="i1", type="medical", town="springfield", lat=40.0, lon=-74.0, priority=1, status="open", assigned_to=None, created_at=datetime.now(timezone.utc))
  patrols = [
    PatrolShift(id="p1", responder_id="r1", town="springfield", lat=40.0001, lon=-74.0001, status="active", starts_at=datetime.now(timezone.utc), ends_at=datetime.now(timezone.utc)),
    PatrolShift(id="p2", responder_id="r2", town="springfield", lat=39.9999, lon=-74.0001, status="active", starts_at=datetime.now(timezone.utc), ends_at=datetime.now(timezone.utc)),
  ]
  nearest = find_nearest(incident, patrols)
  assert nearest is not None
  assert nearest.id == "p1"
