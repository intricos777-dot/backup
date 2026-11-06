# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Mission automation: plan, dispatch, monitor, complete with self-healing."""
from __future__ import annotations
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Sequence, Callable, Awaitable
from .maintenance import DroneMaintenanceWrapper, ComponentReading, DroneHealthStatus
from .flight import FlightWrapper, FlightPlan, Waypoint
from .servicing import ServicingMission
from .debug_wrapper import DroneDebugWrapper
from .circuit_breaker import CircuitBreaker

logger = logging.getLogger("space-edge.drone.mission")

@dataclass
class MissionPlan:
  mission_id: str
  drone_id: str
  satellite_id: str | None = None
  waypoints: list[Waypoint] = field(default_factory=list)
  on_complete: Callable[[dict], Awaitable] | Callable | None = None

class MissionAutomation:
  def __init__(self) -> None:
    self.flight_wrappers: dict[str, FlightWrapper] = {}
    self.missions: dict[str, MissionPlan] = {}

  def register(self, plan: MissionPlan) -> dict:
    fw = self.flight_wrappers.setdefault(plan.drone_id, FlightWrapper(plan.drone_id))
    self.missions[plan.mission_id] = plan
    return {"mission_id": plan.mission_id, "drone_id": plan.drone_id, "status": "registered"}

  def run(self, plan: MissionPlan, readings: Sequence[ComponentReading]) -> dict:
    fw = self.flight_wrappers.setdefault(plan.drone_id, FlightWrapper(plan.drone_id))
    if not fw.pre_flight(readings):
      return {"mission_id": plan.mission_id, "status": "aborted", "reason": "pre_flight_fault"}
    flight = fw.execute(FlightPlan(drone_id=plan.drone_id, waypoints=plan.waypoints))
    servicing = ServicingMission(plan.mission_id, plan.drone_id, plan.satellite_id or "unknown")
    findings = servicing.execute_inspection()
    if plan.satellite_id:
      findings.append(servicing.execute_repair("general"))
    result = servicing.complete()
    result["flight"] = flight
    if plan.on_complete:
      try:
        plan.on_complete(result)
      except Exception as exc:
        logger.error("Mission %s complete callback error: %s", plan.mission_id, exc)
    return result
