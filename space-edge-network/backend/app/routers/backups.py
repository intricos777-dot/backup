# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ..auth import require_scope, TokenData

router = APIRouter()

class BackupMeta(BaseModel):
    chunk_id: str
    satellite_id: str
    size_bytes: int

DB: dict[str, BackupMeta] = {}

@router.get("", dependencies=[Depends(require_scope("satellites:read"))])
async def list_backups(satellite_id: str | None = None):
    items = list(DB.values())
    if satellite_id:
        items = [b for b in items if b.satellite_id == satellite_id]
    return {"items": items}

@router.post("", dependencies=[Depends(require_scope("satellites:write"))])
async def register_backup(meta: BackupMeta):
    DB[meta.chunk_id] = meta
    return meta