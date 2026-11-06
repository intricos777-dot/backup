#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Botchain worker for design-miner: continuously mine and ingest designs."""
from __future__ import annotations
import time, sqlite3, datetime
from pathlib import Path
DB_PATH = Path(__file__).parent.parent / "db" / "designs.sqlite"

def init_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ingest_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            run_at TEXT,
            new_designs INTEGER
        )
    """)
    conn.commit()
    return conn

def run_cycle(conn: sqlite3.Connection):
    try:
        from scrapers.surface_scraper import run_cycle as surface_cycle
        from scrapers.deep_scraper import run_cycle as deep_cycle
    except Exception as e:
        print(f"import error: {e}")
        return 0
    new_surface = surface_cycle(conn)
    new_deep = deep_cycle(conn)
    conn.execute(
        "INSERT INTO ingest_log (source, run_at, new_designs) VALUES (?, ?, ?)",
        ("botchain", datetime.datetime.utcnow().isoformat() + "Z", new_surface + new_deep),
    )
    conn.commit()
    print(f"botchain ingest surface={new_surface} deep={new_deep}")
    return new_surface + new_deep

if __name__ == "__main__":
    conn = init_db()
    while True:
        run_cycle(conn)
        time.sleep(300)
