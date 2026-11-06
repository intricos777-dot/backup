# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Literal

from ..auth import require_scope, TokenData

router = APIRouter()

class WalletEntry(BaseModel):
    coin: str
    wallet: str
    worker: str = "edge"
    pool_url: str | None = None
    encrypted_key: str | None = None

class MinerConfig(BaseModel):
    wallets: list[WalletEntry] = []
    threads: int = 1

DB: dict[str, MinerConfig] = {"default": MinerConfig()}

@router.get("", dependencies=[Depends(require_scope("mining:read"))])
async def list_miners():
    return {"items": [DB.get("default", MinerConfig()).model_dump()]}

@router.post("/wallets", dependencies=[Depends(require_scope("mining:write"))])
async def set_wallets(config: MinerConfig):
    DB["default"] = config
    return config