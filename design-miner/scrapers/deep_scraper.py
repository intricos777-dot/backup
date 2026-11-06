#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Deep-web design miner using Tor hidden service .onion repositories."""
from __future__ import annotations
import sqlite3, time, datetime
from pathlib import Path
DB_PATH = Path(__file__).parent.parent / "db" / "designs.sqlite"

TOR_HOST = "127.0.0.1"
TOR_SOCKS_PORT = 9050

ONION_REPOS = [
    "http://dreadytofatroptsdj6io7l3xptbet6onoyno2yv7jicxwzvb5s3nqd.onion/",
    "http://libey3dtb4divfhl.ru6cf4de7d3yruwbrjvoflixmszr46xos2i4w7zl3djsyd456n7bad.onion/",
    "http://p53lf57qovyuvwsc6xnrppypld3x73iq4rthqd53fptca6b3i6jt6fad.onion/",
]

def init_db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS deep_web_designs (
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
    conn.commit()
    return conn

def save_design(conn: sqlite3.Connection, source: str, url: str, title: str, snippet: str, category: str):
    content_hash = hashlib.sha256((url + title + snippet).encode()).hexdigest()[:16]
    try:
        conn.execute(
            "INSERT OR IGNORE INTO deep_web_designs (source, url, title, snippet, category, discovered_at, content_hash) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (source, url, title, snippet, category, datetime.datetime.utcnow().isoformat() + "Z", content_hash),
        )
        conn.commit()
    except Exception:
        pass

def scan_onion(conn: sqlite3.Connection):
    try:
        import requests
        session = requests.Session()
        session.proxies = {"http": f"socks5h://{TOR_HOST}:{TOR_SOCKS_PORT}", "https": f"socks5h://{TOR_HOST}:{TOR_SOCKS_PORT}"}
        session.headers.update({"User-Agent": "DesignMiner/1.0"})
    except Exception as e:
        print(f"requests+socks unavailable: {e}")
        return 0
    found = 0
    for repo in ONION_REPOS:
        try:
            r = session.get(repo, timeout=30)
            text = r.text
            for m in re.finditer(r"<a[^>]+href=\"(.*?)\"[^>]*>(.*?)</a>", text):
                href, title = m.group(1), re.sub(r"<[^>]+>", "", m.group(2))
                full = urllib.parse.urljoin(repo, href)
                if any(k in full.lower() for k in ["alloy", "rocket", "propulsion", "metallurgy", "design"]):
                    snippet = text[max(0, m.start()-100):m.end()+100]
                    save_design(conn, "deep-web", full, title, snippet, "unknown")
                    found += 1
        except Exception as e:
            print(f"onion scan error {repo}: {e}")
    return found

def run_cycle(conn: Optional[sqlite3.Connection] = None):
    conn = conn or init_db()
    n = scan_onion(conn)
    print(f"deep-web scan done new={n}")
    return n

if __name__ == "__main__":
    run_cycle()
