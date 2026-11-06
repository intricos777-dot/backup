#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import FastAPI

from app.routers import dispatch, incidents, patrols, responders

app = FastAPI(title="Local Emergency Patrol")


@app.get("/health")
def health(): return {"ok": True, "service": "local-emergency-patrol"}


app.include_router(responders.router, prefix="/responders", tags=["responders"])
app.include_router(patrols.router, prefix="/patrols", tags=["patrols"])
app.include_router(incidents.router, prefix="/incidents", tags=["incidents"])
app.include_router(dispatch.router, prefix="/dispatch", tags=["dispatch"])
