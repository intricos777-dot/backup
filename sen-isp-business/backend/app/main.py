# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import os
from fastapi import FastAPI, Header, HTTPException
from typing import Optional, Dict, Any

app = FastAPI(
    title="SEN ISP Business",
    description="Security, Mining, and Network Services for 127 Satalight Deep Grid Network",
    version="1.0.0"
)

@app.get("/health")
async def health():
    return {"ok": True, "service": "sen-isp-business", "network": "127-satalight-deep-grid"}

# Admin auth delegated to app.auth (token-driven; refuses to operate open).
from app.auth import require_admin

# Import all routers
from app.routers import hotspot, earthnet, llm_proxy

app.include_router(hotspot.router, prefix="/hotspot", tags=["hotspot"])
app.include_router(earthnet.router, prefix="/earthnet", tags=["earthnet"])
app.include_router(llm_proxy.router)

# Mount the security and mining routers directly on root paths
from app.services.bde_patrol import patrol as bde_patrol
from app.services.mining_service import mining as mining_service
from app.services.encryption_stack import Layer14Encoder

@app.get("/security/bde/status")
async def bde_status(authorization: str | None = Header(default=None)) -> Dict[str, Any]:
    require_admin(authorization)
    return bde_patrol.get_status()

@app.get("/security/bde/scan")
async def bde_scan(authorization: str | None = Header(default=None)) -> Dict[str, Any]:
    require_admin(authorization)
    return bde_patrol.scan()

@app.post("/security/mode/{mode:str}")
async def set_mode(
    mode: str,
    reason: str = "",
    authorization: str | None = Header(default=None),
) -> Dict[str, Any]:
    require_admin(authorization)
    result = bde_patrol.enforce_mode(mode, reason)
    return {"ok": result, "mode": mode, "reason": reason}

@app.get("/mining/status")
async def mining_status(authorization: str | None = Header(default=None)) -> Dict[str, Any]:
    require_admin(authorization)
    return mining_service.get_status()

@app.post("/mining/start")
async def start_mining(
    threads: Optional[int] = None,
    authorization: str | None = Header(default=None),
) -> Dict[str, Any]:
    require_admin(authorization)
    return mining_service.start_mining(threads)

@app.post("/mining/stop")
async def stop_mining(authorization: str | None = Header(default=None)) -> Dict[str, Any]:
    require_admin(authorization)
    return mining_service.stop_mining()

@app.post("/mining/pause")
async def pause_mining(authorization: str | None = Header(default=None)) -> Dict[str, Any]:
    require_admin(authorization)
    return mining_service.pause_mining()

@app.post("/mining/resume")
async def resume_mining(authorization: str | None = Header(default=None)) -> Dict[str, Any]:
    require_admin(authorization)
    return mining_service.resume_mining()

@app.post("/mining/sweep")
async def sweep_profits(authorization: str | None = Header(default=None)) -> Dict[str, Any]:
    require_admin(authorization)
    return mining_service.sweep_profits()

@app.get("/mining/stats")
async def mining_stats(authorization: str | None = Header(default=None)) -> Dict[str, Any]:
    require_admin(authorization)
    return mining_service.get_stats()

@app.post("/encryption/encrypt")
async def encrypt_data(
    data: str,
    mode: str = "civilian",
    authorization: str | None = Header(default=None),
) -> Dict[str, Any]:
    require_admin(authorization)
    encoder = Layer14Encoder(mode=mode)
    return encoder.encrypt(data.encode())

@app.post("/encryption/decrypt")
async def decrypt_data(
    encrypted: Dict[str, Any],
    mode: str = "civilian",
    authorization: str | None = Header(default=None),
) -> Dict[str, Any]:
    require_admin(authorization)
    encoder = Layer14Encoder(mode=mode)
    return {"decrypted": encoder.decrypt(encrypted).decode()}

@app.get("/encryption/status")
async def encryption_status(authorization: str | None = Header(default=None)) -> Dict[str, Any]:
    require_admin(authorization)
    encoder = Layer14Encoder()
    return encoder.get_status()
