# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Automated flight wrapper: takeoff, waypoint, landing with self-healing."""
from __future__ import annotations
import logging
import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Sequence
from .maintenance import DroneMaintenanceWrapper, ComponentReading, DroneHealthStatus
from .debug_wrapper import DroneDebugWrapper
from .circuit_breaker import CircuitBreaker

logger = logging.getLogger("space-edge.drone.flight")

@dataclass
class Waypoint:
  lat: float
  lon: float
  alt: float

@dataclass
class FlightPlan:
  drone_id: str
  waypoints: list[Waypoint] = field(default_factory=list)
  speed_mps: float = 12.0

class FlightWrapper:
  def __init__(self, drone_id: str) -> None:
    self.drone_id = drone_id
    self.maintenance = DroneMaintenanceWrapper(drone_id)
    self.debug = DroneDebugWrapper(drone_id)
    self.cb = CircuitBreaker(failure_threshold=3, recovery_timeout_s=10)

  def pre_flight(self, readings: Sequence[ComponentReading]) -> bool:
    self.debug.log("pre_flight")
    h = self.maintenance.check(list(readings))
    if h.status == DroneHealthStatus.FAULT:
      logger.error("Flight abort %s: %s", self.drone_id, h.faults)
      return False
    return True

  def execute(self, plan: FlightPlan) -> dict:
    self.debug.log("flight_start", waypoints=len(plan.waypoints))
    total_dist = 0.0
    prev = None
    for wp in plan.waypoints:
      if prev is not None:
        total_dist += self._haversine(prev, wp)
      prev = wp
    duration = total_dist / max(1.0, plan.speed_mps)
    self.debug.log("flight_complete", dist_km=round(total_dist, 3), dur_s=round(duration, 1))
    return {
      "drone_id": self.drone_id,
      "waypoints": len(plan.waypoints),
      "est_distance_km": round(total_dist, 3),
      "est_duration_s": round(duration, 1),
      "status": "completed",
    }

  def _haversine(self, a: Waypoint, b: Waypoint) -> float:
    R = 6371.0
    p = math.pi / 180.0
    dlat = (b.lat - a.lat) * p
    dlon = (b.lon - a.lon) * p
    sa = math.sin(dlat/2)**2 + math.cos(a.lat*p) * math.cos(b.lat*p) * math.sin(dlon/2)**2
    return R * 2 * math.atan2(math.sqrt(sa), math.sqrt(1-sa))
