# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Satellite maintenance automation: health, orbit, backup, mining self-healing."""
from __future__ import annotations
import logging
import os
import time
import threading
from dataclasses import dataclass, field
from satellite.debug_wrapper import SatelliteDebugWrapper
from satellite.circuit_breaker import CircuitBreaker
from datetime import datetime, timezone
from typing import Callable, Awaitable
from enum import Enum

logger = logging.getLogger("space-edge.satellite.maintenance")

class SatelliteHealthStatus(Enum):
  ACTIVE = "active"
  DEGRADED = "degraded"
  DEFUNCT = "defunct"
  REACTIVATED = "reactivated"

@dataclass
class SubsystemReading:
  name: str
  ok: bool
  detail: str = ""

@dataclass
class SatelliteHealth:
  satellite_id: str
  status: SatelliteHealthStatus = SatelliteHealthStatus.ACTIVE
  subsystems: dict[str, SubsystemReading] = field(default_factory=dict)
  last_check: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
  recovery_attempts: int = 0
  recovery_log: list[str] = field(default_factory=list)

class SatelliteMaintenanceWrapper:
  def __init__(self, satellite_id: str) -> None:
    self.satellite_id = satellite_id
    self.health = SatelliteHealth(satellite_id=satellite_id)
    self._lock = threading.Lock()
    self._debug = SatelliteDebugWrapper(satellite_id)
    self._cb = CircuitBreaker()

  def check(self, subsystems: Sequence[SubsystemReading]) -> SatelliteHealth:
    with self._lock:
      self.health.subsystems = {s.name: s for s in subsystems}
      self.health.last_check = datetime.now(timezone.utc)
      failed = [s.name for s in subsystems if not s.ok]
      if not failed:
        self.health.status = SatelliteHealthStatus.ACTIVE
      elif len(failed) <= 1:
        self.health.status = SatelliteHealthStatus.DEGRADED
        self._recover(failed)
      else:
        self.health.status = SatelliteHealthStatus.DEFUNCT
        self._recover(failed)
      return self.health

  def _recover(self, failed: list[str]) -> None:
    for name in failed:
      action = self._recover_one(name)
      if action:
        self.health.recovery_attempts += 1
        self.health.recovery_log.append(f"{name} -> {action}")
        logger.info("Satellite %s self-heal: %s", self.satellite_id, action)
        time.sleep(0.05)

  def _recover_one(self, name: str) -> str | None:
    if name == "power":
      return "switch_to_redundant_bus"
    if name == "comms":
      return "reboot_radio_and_reconnect"
    if name == "thermal":
      return "adjust_heater_pid"
    if name == "backup_store":
      return "purge_corrupted_chunks"
    if name == "mining_worker":
      return "restart_cpu_miner"
    if name == "chain_relay":
      return "reroute_to_backup_hop"
    return None

  def wrap(self, func: Callable[..., Awaitable] | Callable) -> Callable:
    def wrapper(*args, **kwargs):
      try:
        return func(*args, **kwargs)
      except Exception as exc:
        logger.error("Satellite %s runtime fault in %s: %s", self.satellite_id, getattr(func, "__name__", func), exc)
        self.health.status = SatelliteHealthStatus.DEGRADED
        raise
    return wrapper
