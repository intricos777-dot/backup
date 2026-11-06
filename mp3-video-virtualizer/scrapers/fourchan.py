# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""4chan image scraper via public API (no auth)."""
from __future__ import annotations
import json
import time
import urllib.parse
import urllib.request
from typing import List, Dict, Any
from .base import ImageScraper, load_cache, save_cache


class FourChanScraper(ImageScraper):
    source = "4chan"
    rate_limit_sec = 2

    def search(self, query: str, limit: int = 30) -> List[Dict[str, Any]]:
        cached = load_cache(self.source, query)
        if cached is not None:
            return cached[:limit]

        boards = ["wg", "w", "hr", "ic", "cwg"]
        results: List[Dict[str, Any]] = []
        seen = set()
        q_lower = query.lower()

        for board in boards:
            if len(results) >= limit:
                break
            try:
                req = urllib.request.Request(
                    f"https://a.4cdn.org/{board}/catalog.json",
                    headers={"User-Agent": "mp3-viz/1.0"},
                )
                with urllib.request.urlopen(req, timeout=15) as r:
                    catalog = json.loads(r.read().decode())
            except Exception:
                continue

            for page in catalog:
                for thread in page.get("threads", []):
                    if len(results) >= limit:
                        break
                    title = (thread.get("sub") or thread.get("com") or "").lower()
                    if q_lower not in title and query.lower() not in title:
                        continue
                    try:
                        req2 = urllib.request.Request(
                            f"https://a.4cdn.org/{board}/thread/{thread['no']}.json",
                            headers={"User-Agent": "mp3-viz/1.0"},
                        )
                        with urllib.request.urlopen(req2, timeout=10) as r2:
                            posts = json.loads(r2.read().decode())
                        for post in posts.get("posts", []):
                            tim = post.get("tim")
                            ext = post.get("ext", "")
                            if tim and ext:
                                img_url = f"https://i.4cdn.org/{board}/{tim}{ext}"
                                if img_url not in seen:
                                    seen.add(img_url)
                                    results.append({
                                        "url": img_url,
                                        "title": post.get("sub") or post.get("com", "")[:80],
                                        "source": f"/{board}/",
                                        "width": post.get("w"),
                                        "height": post.get("h"),
                                    })
                    except Exception:
                        continue
            time.sleep(self.rate_limit_sec)

        save_cache(self.source, query, results)
        return results[:limit]
