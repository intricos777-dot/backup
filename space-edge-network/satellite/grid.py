# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Satalight grid: aggregate satellite/drone health and auto-dispatch maintenance."""
from __future__ import annotations
import logging
from datetime import datetime, timezone
from typing import Sequence
from satellite.maintenance import SatelliteMaintenanceWrapper, SatelliteHealth, SubsystemReading, SatelliteHealthStatus
from drone.maintenance import DroneMaintenanceWrapper, ComponentReading, DroneHealthStatus
from drone.servicing import ServicingMission

logger = logging.getLogger("space-edge.grid")

class SatalightGrid:
  def __init__(self) -> None:
    self.satellites: dict[str, SatelliteMaintenanceWrapper] = {}
    self.drones: dict[str, DroneMaintenanceWrapper] = {}
    self.missions: dict[str, ServicingMission] = {}

  def register_satellite(self, satellite_id: str) -> SatelliteMaintenanceWrapper:
    wrapper = SatelliteMaintenanceWrapper(satellite_id)
    self.satellites[satellite_id] = wrapper
    return wrapper

  def register_drone(self, drone_id: str) -> DroneMaintenanceWrapper:
    wrapper = DroneMaintenanceWrapper(drone_id)
    self.drones[drone_id] = wrapper
    return wrapper

  def inspect_satellite(self, satellite_id: str, subsystems: Sequence[SubsystemReading]) -> SatelliteHealth:
    wrapper = self.satellites.get(satellite_id)
    if not wrapper:
      raise KeyError(f"unknown satellite {satellite_id}")
    return wrapper.check(list(subsystems))

  def check_drone(self, drone_id: str, readings: Sequence[ComponentReading]) -> DroneHealth:
    wrapper = self.drones.get(drone_id)
    if not wrapper:
      raise KeyError(f"unknown drone {drone_id}")
    return wrapper.check(list(readings))

  def dispatch_maintenance(self, drone_id: str, satellite_id: str) -> ServicingMission:
    mission_id = f"maint-{satellite_id}-{int(datetime.now(timezone.utc).timestamp())}"
    mission = ServicingMission(mission_id, drone_id, satellite_id)
    self.missions[mission_id] = mission
    logger.info("Dispatched maintenance %s: drone %s -> satellite %s", mission_id, drone_id, satellite_id)
    return mission

  def grid_health(self) -> dict:
    sat_health = []
    for sid, wrapper in self.satellites.items():
      sat_health.append({
        "id": sid,
        "status": wrapper.health.status.value,
        "recovery_attempts": wrapper.health.recovery_attempts,
        "failed": [k for k,v in wrapper.health.subsystems.items() if not v.ok],
      })
    drone_health = []
    for did, wrapper in self.drones.items():
      drone_health.append({
        "id": did,
        "status": wrapper.health.status.value,
        "faults": wrapper.health.faults,
      })
    return {
      "timestamp": datetime.now(timezone.utc).isoformat(),
      "satellites": sat_health,
      "drones": drone_health,
      "missions": len(self.missions),
    }
