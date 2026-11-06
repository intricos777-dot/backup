# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Supplier sync workflow — local-only manifest updates."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import json

from integrations.supplier_registry import load, save, add_supplier

SYNC_LOG = Path(__file__).resolve().parent.parent / "data" / "supplier_sync_log.json"

def _log(entry: dict) -> None:
    data = []
    if SYNC_LOG.exists():
        try:
            data = json.loads(SYNC_LOG.read_text(encoding="utf-8"))
        except Exception:
            data = []
    data.append(entry)
    SYNC_LOG.write_text(json.dumps(data, indent=2), encoding="utf-8")

def sync_suppliers(items: list[dict]) -> dict:
    added = []
    for item in items:
        added.append(add_supplier(item))
    _log({
        "ran_at": datetime.now(timezone.utc).isoformat(),
        "added_count": len(added),
        "items": added,
    })
    return {"added": len(added), "suppliers": added}
