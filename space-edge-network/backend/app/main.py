# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager

from .auth import get_current_token, require_scope
from .routers import (
    health, satellites, drones, ground, missions, 
    drone_health, satellite_health, grid, drone_missions, 
    neuromorphic, mining, security, quantum_loop
)

# ─── Lifespan ────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("[SEN] Space Edge Network starting up...")
    print("[SEN] Auth module loaded")
    yield
    # Shutdown
    print("[SEN] Space Edge Network shutting down...")

# ─── App Creation ────────────────────────────────────────────────

app = FastAPI(
    title="Space Edge Network",
    version="0.2.0",
    description="Satellite chain ISP + servicing drone ops — Secured",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# ─── Security Middleware ────────────────────────────────────────

# CORS - restrictive by default
allowed_origins = [
    "http://localhost:3000",
    "http://localhost:8080", 
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8080",
]
env_origins = __import__("os").getenv("SEN_ALLOWED_ORIGINS", "").split(",")
allowed_origins.extend([o.strip() for o in env_origins if o.strip()])

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["Authorization", "Content-Type", "X-API-Key"],
    expose_headers=["X-Request-ID"],
    max_age=3600,
)

# Trusted Host
allowed_hosts = ["localhost", "127.0.0.1", "0.0.0.0"]
env_hosts = __import__("os").getenv("SEN_ALLOWED_HOSTS", "").split(",")
allowed_hosts.extend([h.strip() for h in env_hosts if h.strip()])
app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)

# ─── Public Routes (No Auth) ────────────────────────────────────

app.include_router(health.router, prefix="/health", tags=["health"])

# ─── Protected Routes (Require Auth) ────────────────────────────

# All /v1 routes require authentication
# Specific scopes defined in each router

app.include_router(
    satellites.router, 
    prefix="/v1/satellites", 
    tags=["satellites"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    drones.router, 
    prefix="/v1/drones", 
    tags=["drones"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    ground.router, 
    prefix="/v1/ground", 
    tags=["ground"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    missions.router, 
    prefix="/v1/missions", 
    tags=["missions"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    drone_missions.router, 
    prefix="/v1/drone-missions", 
    tags=["drone-missions"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    drone_health.router, 
    prefix="/v1/drone-health", 
    tags=["drone-health"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    satellite_health.router, 
    prefix="/v1/satellite-health", 
    tags=["satellite-health"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    grid.router, 
    prefix="/v1/grid", 
    tags=["grid"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    neuromorphic.router, 
    prefix="/v1/neuromorphic", 
    tags=["neuromorphic"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    mining.router, 
    prefix="/v1/mining", 
    tags=["mining"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    security.router, 
    prefix="/v1/security", 
    tags=["security"],
    dependencies=[Depends(get_current_token)]
)
app.include_router(
    quantum_loop.router, 
    prefix="/v1/quantum", 
    tags=["quantum"],
    dependencies=[Depends(get_current_token)]
)

# ─── Auth Endpoints ─────────────────────────────────────────────

from .routers import auth as auth_router
app.include_router(auth_router.router, prefix="/v1/auth", tags=["auth"])

# ─── Root ────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "service": "Space Edge Network",
        "version": "0.2.0",
        "status": "operational",
        "auth_required": True,
        "docs": "/docs"
    }