# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local inventory manifest for imported goods."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import json

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "inventory.json"

def load() -> list[dict]:
    if DATA_PATH.exists():
        try:
            return json.loads(DATA_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []

def save(items: list[dict]) -> None:
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(items, indent=2), encoding="utf-8")

def add_item(item: dict) -> dict:
    items = load()
    item.setdefault("id", len(items) + 1)
    item.setdefault("created_at", datetime.now(timezone.utc).isoformat())
    items.append(item)
    save(items)
    return item

def list_items() -> list[dict]:
    return load()
