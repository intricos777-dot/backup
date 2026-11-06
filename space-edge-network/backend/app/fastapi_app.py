# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from fastapi import FastAPI
from .routers import health, satellites, drones, ground, missions, drone_health, satellite_health, grid, drone_missions, neuromorphic

app = FastAPI(title="Space Edge Network", version="0.1.0")
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(drone_health.router, prefix="/v1/drone-health", tags=["drone-health"])
app.include_router(satellite_health.router, prefix="/v1/satellite-health", tags=["satellite-health"])
app.include_router(grid.router, prefix="/v1/grid", tags=["grid"])
app.include_router(satellites.router, prefix="/v1/satellites", tags=["satellites"])
app.include_router(drones.router, prefix="/v1/drones", tags=["drones"])
app.include_router(ground.router, prefix="/v1/ground", tags=["ground"])
app.include_router(missions.router, prefix="/v1/missions", tags=["missions"])
app.include_router(drone_missions.router, prefix="/v1/drone-missions", tags=["drone-missions"])
app.include_router(neuromorphic.router, prefix="/v1/neuromorphic", tags=["neuromorphic"])
