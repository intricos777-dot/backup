# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Sequence

from ..auth import require_scope, TokenData

router = APIRouter()

class PatrolQuery(BaseModel):
    query: str
    min_stars: int = 50

@router.post("", dependencies=[Depends(require_scope("security:write"))])
async def run_patrol(queries: Sequence[PatrolQuery]):
    from security.bde.patrols.scheduler import PatrolScheduler
    scheduler = PatrolScheduler()
    runs = scheduler.run([q.query for q in queries], min_stars=queries[0].min_stars if queries else 50)
    return {
        "items": [
            {
                "query": r.query,
                "recommended": [
                    {"repo": c.repo, "stars": c.stars, "language": c.language, "topics": c.topics}
                    for c in r.recommended
                ],
            }
            for r in runs
        ]
    }

@router.get("", dependencies=[Depends(require_scope("security:read"))])
async def latest_patrols():
    from security.bde.patrols.scheduler import PatrolScheduler
    scheduler = PatrolScheduler()
    return {"items": scheduler.latest()}