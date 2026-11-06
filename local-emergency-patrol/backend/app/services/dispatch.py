# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Nearest-available-responder dispatch."""
from __future__ import annotations

import math
from typing import Sequence

from app.models.schemas import PatrolShift, Incident


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
  R = 6371000.0
  phi1, phi2 = math.radians(lat1), math.radians(lat2)
  dphi = math.radians(lat2 - lat1)
  dlambda = math.radians(lon2 - lon1)
  a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
  c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
  return R * c


def find_nearest(incident: Incident, patrols: Sequence[PatrolShift]) -> PatrolShift | None:
  candidates = [p for p in patrols if p.status == "active" and p.town == incident.town]
  if not candidates:
    return None
  return sorted(candidates, key=lambda p: _haversine_m(incident.lat, incident.lon, p.lat, p.lon))[0]
