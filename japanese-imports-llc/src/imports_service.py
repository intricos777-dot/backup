#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from __future__ import annotations
import json
from pathlib import Path
from fastapi import FastAPI

app = FastAPI(title="Japanese Imports LLC")
DATA = Path(__file__).resolve().parents[1] / "data" / "shipments.json"
_state = {"shipments": []}
if DATA.exists():
    _state["shipments"] = json.loads(DATA.read_text())

@app.get("/health")
def health(): return {"ok": True, "service": "japanese-imports-llc", "shipments": len(_state["shipments"])}

@app.get("/shipments")
def shipments(): return _state["shipments"]
