#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Design miner: surface-web scraper for metallurgy and rocket theoretical designs."""
from __future__ import annotations
import json, os, re, time, hashlib, sqlite3, urllib.parse, datetime
from pathlib import Path
from typing import Optional

SEARCH_QUERIES = [
    "metallurgy theoretical new alloy design 2025",
    "additive manufacturing alloy design theoretical",
    "high-entropy alloy new theoretical composition",
    "rocket propulsion theoretical new design 2025",
    "space propulsion nuclear thermal fusion theoretical",
    "rotating detonation engine design theoretical",
    "Mariana Trench legend mystery deep sea",
]

DB_PATH = Path(__file__).parent.parent / "db" / "designs.sqlite"

def init_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS designs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            url TEXT UNIQUE,
            title TEXT,
            snippet TEXT,
            category TEXT,
            discovered_at TEXT,
            content_hash TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keyword TEXT,
            url TEXT,
            title TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    return conn

def hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

def save_design(conn: sqlite3.Connection, source: str, url: str, title: str, snippet: str, category: str):
    content_hash = hash_text(url + title + snippet)
    try:
        conn.execute(
            "INSERT OR IGNORE INTO designs (source, url, title, snippet, category, discovered_at, content_hash) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (source, url, title, snippet, category, datetime.datetime.utcnow().isoformat() + "Z", content_hash),
        )
        conn.commit()
        return True
    except Exception:
        return False

def save_alert(conn: sqlite3.Connection, keyword: str, url: str, title: str):
    try:
        conn.execute(
            "INSERT OR IGNORE INTO alerts (keyword, url, title, created_at) VALUES (?, ?, ?, ?)",
            (keyword, url, title, datetime.datetime.utcnow().isoformat() + "Z"),
        )
        conn.commit()
    except Exception:
        pass

def search_surface(conn: sqlite3.Connection, query: str, category: str, source: str = "surface-web"):
    from urllib.request import Request, urlopen
    from urllib.parse import quote_plus
    url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; DesignMiner/1.0)"})
    try:
        with urlopen(req, timeout=20) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"search error: {e}")
        return 0
    results = 0
    for m in re.finditer(r'<a[^>]+class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html):
        link = m.group(1)
        title = re.sub(r"<[^>]+>", "", m.group(2))
        snip_m = re.search(r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>', html[m.start():])
        snippet = re.sub(r"<[^>]+>", "", snip_m.group(1)) if snip_m else ""
        if save_design(conn, source, link, title, snippet, category):
            results += 1
        if "mariana" in (title + snippet).lower() or "trench legend" in (title + snippet).lower():
            save_alert(conn, "mariana_trench_legend", link, title)
            print(f"ALERT: Mariana trench legend hit: {title}")
    return results

def run_cycle(conn: Optional[sqlite3.Connection] = None):
    conn = conn or init_db()
    total = 0
    for q in SEARCH_QUERIES:
        cat = "metallurgy" if "metallurgy" in q or "alloy" in q else "rocketry" if "rocket" in q or "propulsion" in q else "ocean"
        n = search_surface(conn, q, category=cat)
        total += n
        print(f"query={q!r} hits={n}")
        time.sleep(2)
    print(f"cycle done total_new={total}")
    return total

if __name__ == "__main__":
    run_cycle()
