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

class DragoonRuntime(BaseModel):
    mode: str
    chain_id: str | None = None

class AssetChunk(BaseModel):
    path: str
    stage_id: str
    offset: int = 0
    size: int = 0
    node_hint: int = 0

RUNTIME = DragoonRuntime(mode='local', chain_id=None)
ASSETS: list[AssetChunk] = []

@router.get('/runtime', dependencies=[Depends(require_scope("neuromorphic:read"))])
async def get_runtime():
    return RUNTIME

@router.post('/runtime', dependencies=[Depends(require_scope("neuromorphic:write"))])
async def set_runtime(body: DragoonRuntime):
    global RUNTIME
    RUNTIME = body
    return RUNTIME

@router.get('/assets', dependencies=[Depends(require_scope("neuromorphic:read"))])
async def list_assets():
    return {'items': ASSETS}

@router.post('/assets', dependencies=[Depends(require_scope("neuromorphic:write"))])
async def add_asset(chunk: AssetChunk):
    ASSETS.append(chunk)
    return chunk