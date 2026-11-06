# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Literal

from ..auth import require_scope, TokenData

router = APIRouter()

class QuantumNode(BaseModel):
    node_id: str
    hostname: str
    ip_addresses: list[str]
    cpu_cores: int
    gpu_count: int
    status: str = "offline"

DB: dict[str, QuantumNode] = {}

@router.get("", dependencies=[Depends(require_scope("admin:*"))])
async def list_nodes():
    return {"items": list(DB.values())}

@router.post("", dependencies=[Depends(require_scope("admin:*"))])
async def register_node(node: QuantumNode):
    DB[node.node_id] = node
    return node

@router.post("/{node_id}/attach", dependencies=[Depends(require_scope("admin:*"))])
async def attach_node(node_id: str):
    node = DB.get(node_id)
    if not node:
        return {"error": "not found"}
    node.status = "attached"
    return node

@router.post("/{node_id}/detach", dependencies=[Depends(require_scope("admin:*"))])
async def detach_node(node_id: str):
    node = DB.get(node_id)
    if not node:
        return {"error": "not found"}
    node.status = "offline"
    return node