# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Literal

from ..auth import require_scope, TokenData

router = APIRouter()

class SecurityHealth(BaseModel):
    lin_enabled: bool = True
    bde_enabled: bool = True
    ids_enabled: bool = True
    audit_enabled: bool = True

@router.get("", response_model=SecurityHealth, dependencies=[Depends(require_scope("security:read"))])
async def security_health():
    return SecurityHealth()

@router.post("/audit", dependencies=[Depends(require_scope("security:write"))])
async def audit_event(actor: str, action: str, target: str, outcome: Literal["success","failure","denied"], detail: str = ""):
    from app.services.security import audit
    rec = audit.log(actor=actor, action=action, target=target, outcome=outcome, detail=detail)
    return {"logged": True, "event": rec.__dict__}

@router.post("/lin/scan", dependencies=[Depends(require_scope("security:write"))])
async def lin_scan(paths: list[str]):
    # Validate paths to prevent directory traversal
    safe_paths = []
    for p in paths:
        # Only allow relative paths within allowed directories
        if not p.startswith("/") and ".." not in p:
            safe_paths.append(p)
    if not safe_paths:
        return {"error": "No valid paths provided"}
    
    from app.services.security import lin
    report = lin.scan_paths(safe_paths)
    return {"scanned_paths": report.scanned_paths, "findings": [f.__dict__ for f in report.findings]}