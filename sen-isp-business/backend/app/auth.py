# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import os
from fastapi import Header, HTTPException

# Admin/admin-control token for the SEN ISP Business service.
# When not configured the service refuses to serve control endpoints
# (returns 503) instead of operating open.


def _admin_token() -> str:
    # Read at call time so a restart-free token change takes effect.
    return os.environ.get("SEN_ISP_ADMIN_TOKEN", "").strip()


def require_admin(authorization: str | None = Header(default=None)) -> None:
    token = _admin_token()
    if not token:
        raise HTTPException(
            status_code=503,
            detail="admin token not configured",
        )
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing admin token")
    if authorization.split(" ", 1)[1].strip() != token:
        raise HTTPException(status_code=403, detail="invalid admin token")
