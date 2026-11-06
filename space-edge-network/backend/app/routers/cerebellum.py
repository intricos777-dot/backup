# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Literal
from datetime import datetime

from ..auth import require_scope, TokenData

router = APIRouter()

class CerebellumNode(BaseModel):
    node_id: str
    satellite_id: str
    chain_id: str
    status: Literal["online", "offline", "syncing"]
    loaded_agents: list[str] = []
    last_heartbeat: datetime | None = None

DB: dict[str, CerebellumNode] = {}

@router.get("", dependencies=[Depends(require_scope("neuromorphic:read"))])
async def list_nodes(chain_id: str | None = None):
    items = list(DB.values())
    if chain_id:
        items = [n for n in items if n.chain_id == chain_id]
    return {"items": items}

@router.post("", dependencies=[Depends(require_scope("neuromorphic:write"))])
async def register_node(node: CerebellumNode):
    DB[node.node_id] = node
    return node