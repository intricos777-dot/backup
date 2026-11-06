#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Notify on new design discoveries and Mariana trench legend alerts."""
from __future__ import annotations
import sqlite3, json
from pathlib import Path
DB_PATH = Path(__file__).parent.parent / "db" / "designs.sqlite"

def latest_designs(limit: int = 20):
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM designs ORDER BY discovered_at DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]

def latest_alerts(limit: int = 20):
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM alerts ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]

if __name__ == "__main__":
    designs = latest_designs()
    alerts = latest_alerts()
    print(json.dumps({"designs": designs, "alerts": alerts}, indent=2))
