# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from datetime import datetime
from typing import Literal

from ..auth import require_scope, TokenData

router = APIRouter()

class NeuromorphicNode(BaseModel):
    node_id: str
    satellite_id: str
    chain_id: str
    status: Literal["online", "offline", "syncing"]
    loaded_agents: list[str] = []
    last_heartbeat: datetime | None = None
    actions: list[str] = []
    role: str | None = None

@router.get("", dependencies=[Depends(require_scope("neuromorphic:read"))])
async def list_neuromorphic_nodes():
    from ..services.neuromorphic_sync import sync_all
    return {"items": sync_all()}

@router.get("/{name}", dependencies=[Depends(require_scope("neuromorphic:read"))])
async def get_neuromorphic_node(name: str):
    from ..services.neuromorphic_sync import node_for_name
    node = node_for_name(name)
    if not node:
        return {"items": [], "not_found": name}
    return {"items": [node]}