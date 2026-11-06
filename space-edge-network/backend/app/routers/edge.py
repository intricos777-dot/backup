# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Literal

from ..auth import require_scope, TokenData

router = APIRouter()

class EdgeStatus(BaseModel):
    status: Literal["disconnected","connecting","connected","failed"]
    uplink: str | None = None
    chain_id: str | None = None
    last_error: str | None = None

DB = {"default": None}

@router.get("", response_model=EdgeStatus, dependencies=[Depends(require_scope("grid:read"))])
async def edge_status():
    from ground.isp.edge.client import EarthnetEdgeClient
    client = EarthnetEdgeClient()
    status = client.connection
    return EdgeStatus(status=status.status, uplink=status.uplink, chain_id=status.chain_id, last_error=status.last_error)

@router.post("/connect", dependencies=[Depends(require_scope("grid:write"))])
async def edge_connect():
    from ground.isp.edge.client import EarthnetEdgeClient
    client = EarthnetEdgeClient()
    status = client.connect()
    return {"connected": status.status == "connected", "uplink": status.uplink, "chain_id": status.chain_id}

@router.post("/disconnect", dependencies=[Depends(require_scope("grid:write"))])
async def edge_disconnect():
    from ground.isp.edge.client import EarthnetEdgeClient
    client = EarthnetEdgeClient()
    status = client.disconnect()
    return {"disconnected": status.status == "disconnected", "last_error": status.last_error}