# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Literal

from ..auth import require_scope, TokenData
from satellite.grid import SatalightGrid
from satellite.telemetry import TelemetrySample

router = APIRouter()

grid = SatalightGrid()

class TelemetryIn(BaseModel):
    satellite_id: str
    battery: float = 1.0
    temperature: float = 20.0
    signal: float = 1.0
    cpu: float = 0.2
    mining_hashes: int = 0
    backup_chunks: int = 0
    chain_hops: int = 1

@router.get("/health", dependencies=[Depends(require_scope("grid:read"))])
async def grid_health():
    return grid.grid_health()

@router.post("/satellites/{satellite_id}/register", dependencies=[Depends(require_scope("satellites:write"))])
async def register_satellite(satellite_id: str):
    grid.register_satellite(satellite_id)
    return {"satellite_id": satellite_id, "status": "registered"}

@router.post("/drones/{drone_id}/register", dependencies=[Depends(require_scope("drones:write"))])
async def register_drone(drone_id: str):
    grid.register_drone(drone_id)
    return {"drone_id": drone_id, "status": "registered"}

@router.post("/telemetry", dependencies=[Depends(require_scope("satellites:write"))])
async def ingest_telemetry(sample: TelemetryIn):
    wrapper = grid.satellites.setdefault(sample.satellite_id, grid.register_satellite(sample.satellite_id))
    ts = TelemetrySample(
        satellite_id=sample.satellite_id,
        battery=sample.battery,
        temperature=sample.temperature,
        signal=sample.signal,
        cpu=sample.cpu,
        mining_hashes=sample.mining_hashes,
        backup_chunks=sample.backup_chunks,
        chain_hops=sample.chain_hops,
    )
    health = grid.inspect_satellite(sample.satellite_id, ts.to_subsystem_readings())
    return {
        "satellite_id": sample.satellite_id,
        "status": health.status.value,
        "failed": [k for k,v in health.subsystems.items() if not v.ok],
        "recovery_log": health.recovery_log,
    }