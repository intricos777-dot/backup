# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from fastapi import FastAPI
from .routers import health, transport, scheduler

app = FastAPI(title="Quantum Loop", version="0.1.0")
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(transport.router, prefix="/v1/transport", tags=["transport"])
app.include_router(scheduler.router, prefix="/v1/scheduler", tags=["scheduler"])
