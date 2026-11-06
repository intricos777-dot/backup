# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
import json
import sqlite3
import threading
import time
import uuid
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "landbridge.db"

_lock = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS drivers (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    pin TEXT NOT NULL,
    token TEXT,
    units TEXT DEFAULT 'imperial',
    region TEXT DEFAULT 'global',
    created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS loads (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    weight_kg REAL,
    rate_cents INTEGER,
    status TEXT NOT NULL DEFAULT 'open',
    driver_id TEXT,
    claimed_at INTEGER,
    started_at INTEGER,
    delivered_at INTEGER,
    pod TEXT,
    created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS gps_fixes (
    driver_id TEXT NOT NULL,
    lat REAL NOT NULL,
    lng REAL NOT NULL,
    speed_kmh REAL,
    heading REAL,
    ts INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS checkins (
    id TEXT PRIMARY KEY,
    load_id TEXT NOT NULL,
    driver_id TEXT NOT NULL,
    code TEXT NOT NULL,
    note TEXT,
    ts INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_loads_status ON loads(status);
CREATE INDEX IF NOT EXISTS idx_gps_driver ON gps_fixes(driver_id, ts DESC);
"""


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db() -> None:
    with _lock, _connect() as conn:
        conn.executescript(SCHEMA)


def now() -> int:
    return int(time.time())


def gen_id() -> str:
    return uuid.uuid4().hex[:12]


def query(sql: str, params: tuple = ()) -> list[dict]:
    with _lock, _connect() as conn:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]


def query_one(sql: str, params: tuple = ()) -> dict | None:
    with _lock, _connect() as conn:
        row = conn.execute(sql, params).fetchone()
        return dict(row) if row else None


def execute(sql: str, params: tuple = ()) -> None:
    with _lock, _connect() as conn:
        conn.execute(sql, params)
