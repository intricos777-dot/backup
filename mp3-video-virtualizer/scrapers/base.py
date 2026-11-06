# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Base scraper interface + local disk cache."""
from __future__ import annotations
from abc import ABC, abstractmethod
from pathlib import Path
import json
import time
import hashlib

CACHE_DIR = Path(__file__).resolve().parent.parent / "cache" / "image_db"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _cache_path(source: str, query: str) -> Path:
    key = hashlib.sha256(f"{source}:{query}".encode()).hexdigest()[:16]
    return CACHE_DIR / f"{source}_{key}.json"


def load_cache(source: str, query: str, ttl_hours: int = 6) -> list[dict] | None:
    p = _cache_path(source, query)
    if not p.exists():
        return None
    age = time.time() - p.stat().st_mtime
    if age > ttl_hours * 3600:
        return None
    try:
        return json.loads(p.read_text())
    except Exception:
        return None


def save_cache(source: str, query: str, data: list[dict]) -> None:
    p = _cache_path(source, query)
    p.write_text(json.dumps(data, indent=2))


class ImageScraper(ABC):
    source: str = "base"
    rate_limit_sec: int = 2

    @abstractmethod
    def search(self, query: str, limit: int = 30) -> list[dict]:
        """Return list of {url, title, source, width, height}."""
        ...
