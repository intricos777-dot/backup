# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""SQLite store for market research library."""
from __future__ import annotations
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "market_library.db"

def init_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS sources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_class TEXT NOT NULL,
        name TEXT NOT NULL,
        url TEXT,
        retrieved_at TEXT NOT NULL,
        payload TEXT NOT NULL
    )""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS snippets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id INTEGER NOT NULL,
        topic TEXT NOT NULL,
        title TEXT,
        content TEXT NOT NULL,
        FOREIGN KEY(source_id) REFERENCES sources(id)
    )""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS searches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        query TEXT NOT NULL,
        asset_class TEXT,
        created_at TEXT NOT NULL,
        result_count INTEGER NOT NULL
    )""")
    conn.commit()
    return conn

def upsert_source(conn: sqlite3.Connection, asset_class: str, name: str, url: str | None, payload: dict) -> int:
    now = datetime.utcnow().isoformat() + "Z"
    cur = conn.execute(
        "INSERT INTO sources(asset_class,name,url,retrieved_at,payload) VALUES(?,?,?,?,?)",
        (asset_class, name, url, now, json_dumps(payload)),
    )
    conn.commit()
    return cur.lastrowid

def insert_snippets(conn: sqlite3.Connection, source_id: int, snippets: list[dict]) -> None:
    rows = []
    for s in snippets:
        rows.append((source_id, s.get("topic",""), s.get("title",""), s.get("content","")))
    conn.executemany("INSERT INTO snippets(source_id,topic,title,content) VALUES(?,?,?,?)", rows)
    conn.commit()

def search_snippets(conn: sqlite3.Connection, query: str, asset_class: str | None = None, limit: int = 50) -> list[dict]:
    q = f"%{query.lower()}%"
    if asset_class:
        cur = conn.execute("""
        SELECT s.asset_class, s.name, s.url, sn.topic, sn.title, sn.content
        FROM snippets sn
        JOIN sources s ON s.id = sn.source_id
        WHERE (LOWER(sn.content) LIKE ? OR LOWER(sn.title) LIKE ? OR LOWER(sn.topic) LIKE ?) AND s.asset_class = ?
        ORDER BY sn.id DESC
        LIMIT ?""", (q, q, q, asset_class, limit))
    else:
        cur = conn.execute("""
        SELECT s.asset_class, s.name, s.url, sn.topic, sn.title, sn.content
        FROM snippets sn
        JOIN sources s ON s.id = sn.source_id
        WHERE LOWER(sn.content) LIKE ? OR LOWER(sn.title) LIKE ? OR LOWER(sn.topic) LIKE ?
        ORDER BY sn.id DESC
        LIMIT ?""", (q, q, q, limit))
    return [dict(r) for r in cur.fetchall()]

def log_search(conn: sqlite3.Connection, query: str, asset_class: str | None, result_count: int) -> None:
    conn.execute("INSERT INTO searches(query,asset_class,created_at,result_count) VALUES(?,?,?,?)",
                 (query, asset_class, datetime.utcnow().isoformat()+"Z", result_count))
    conn.commit()

def get_stats(conn: sqlite3.Connection) -> dict:
    cur = conn.execute("SELECT asset_class, COUNT(*) FROM sources GROUP BY asset_class")
    return {r[0]: r[1] for r in cur.fetchall()}

def json_dumps(obj) -> str:
    import json
    return json.dumps(obj, ensure_ascii=True, default=str)
