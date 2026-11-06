# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local shipment manifest generator for import records."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import json

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "shipments.json"

def load() -> list[dict]:
    if DATA_PATH.exists():
        try:
            return json.loads(DATA_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []

def save(shipments: list[dict]) -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(shipments, indent=2), encoding="utf-8")

def create_shipment(supplier_name: str, items: list[dict], carrier: str = "TBD") -> dict:
    shipments = load()
    shipment = {
        "id": len(shipments) + 1,
        "supplier_name": supplier_name,
        "items": items,
        "carrier": carrier,
        "status": "draft",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    shipments.append(shipment)
    save(shipments)
    return shipment

def list_shipments() -> list[dict]:
    return load()
