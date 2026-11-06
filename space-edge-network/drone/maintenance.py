# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Drone maintenance automation: pre-flight, in-flight, post-flight self-healing."""
from __future__ import annotations
import logging
import time
import threading
from dataclasses import dataclass, field
from drone.debug_wrapper import DroneDebugWrapper
from drone.circuit_breaker import CircuitBreaker
from datetime import datetime, timezone
from typing import Callable, Awaitable
from enum import Enum

logger = logging.getLogger("space-edge.drone.maintenance")

class DroneHealthStatus(Enum):
  NOMINAL = "nominal"
  DEGRADED = "degraded"
  FAULT = "fault"
  GROUNDED = "grounded"

@dataclass
class ComponentReading:
  name: str
  value: float
  unit: str = ""
  low: float | None = None
  high: float | None = None

@dataclass
class DroneHealth:
  drone_id: str
  status: DroneHealthStatus = DroneHealthStatus.NOMINAL
  faults: list[str] = field(default_factory=list)
  components: dict[str, ComponentReading] = field(default_factory=dict)
  last_check: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
  auto_actions: list[str] = field(default_factory=list)

class DroneMaintenanceWrapper:
  def __init__(self, drone_id: str) -> None:
    self.drone_id = drone_id
    self.health = DroneHealth(drone_id=drone_id)
    self._lock = threading.Lock()
    self._fault_count: dict[str, int] = {}
    self._debug = DroneDebugWrapper(drone_id)
    self._cb = CircuitBreaker()

  def check(self, readings: list[ComponentReading]) -> DroneHealth:
    with self._lock:
      self.health.status = DroneHealthStatus.NOMINAL
      self.health.faults = []
      self.health.components = {r.name: r for r in readings}
      self.health.last_check = datetime.now(timezone.utc)
      for r in readings:
        fault = False
        if r.low is not None and r.value < r.low:
          fault = True
        if r.high is not None and r.value > r.high:
          fault = True
        if fault:
          self.health.faults.append(r.name)
          self._fault_count[r.name] = self._fault_count.get(r.name, 0) + 1
          logger.warning("Drone %s fault: %s = %s%s", self.drone_id, r.name, r.value, r.unit)
        else:
          self._fault_count.pop(r.name, None)
      if self.health.faults:
        if any(c >= 3 for c in self._fault_count.values()):
          self.health.status = DroneHealthStatus.FAULT
          self._attempt_recovery()
        else:
          self.health.status = DroneHealthStatus.DEGRADED
      return self.health

  def _attempt_recovery(self) -> None:
    actions = []
    for name in self.health.faults:
      action = self._recover(name)
      if action:
        actions.append(action)
    self.health.auto_actions = actions
    if actions:
      logger.info("Drone %s self-healing attempted: %s", self.drone_id, actions)
      time.sleep(0.05)  # simulate recovery work
      self.health.status = DroneHealthStatus.DEGRADED
      for name in self.health.faults:
        self._fault_count[name] = max(0, self._fault_count.get(name, 0) - 2)

  def _recover(self, component: str) -> str | None:
    if component == "battery":
      return "throttle_power_save_mode"
    if component == "gps":
      return "switch_to_dead_reckoning"
    if component == "motor":
      return "reduce_thrust_and_land"
    if component == "comms":
      return "switch_backup_radio"
    return None

  def wrap(self, func: Callable[..., Awaitable] | Callable) -> Callable:
    def wrapper(*args, **kwargs):
      try:
        return func(*args, **kwargs)
      except Exception as exc:
        logger.error("Drone %s runtime fault in %s: %s", self.drone_id, getattr(func, "__name__", func), exc)
        self.health.status = DroneHealthStatus.FAULT
        self.health.faults.append("runtime")
        raise
    return wrapper
