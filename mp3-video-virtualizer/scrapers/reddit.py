# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Reddit image scraper via public JSON endpoints (no auth)."""
from __future__ import annotations
import json
import time
import urllib.parse
import urllib.request
from typing import List, Dict, Any
from .base import ImageScraper, load_cache, save_cache


class RedditScraper(ImageScraper):
    source = "reddit"
    rate_limit_sec = 3

    def search(self, query: str, limit: int = 30) -> List[Dict[str, Any]]:
        cached = load_cache(self.source, query)
        if cached is not None:
            return cached[:limit]

        q = urllib.parse.quote(query)
        subs = ["pics", "wallpapers", "art", "conceptart", "weird"]
        results: List[Dict[str, Any]] = []
        seen = set()

        for sub in subs:
            if len(results) >= limit:
                break
            url = f"https://www.reddit.com/r/{sub}/search.json?q={q}&restrict_sr=1&limit=25&sort=top&t=month"
            req = urllib.request.Request(url, headers={"User-Agent": "mp3-viz/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=15) as r:
                    data = json.loads(r.read().decode())
                for child in data.get("data", {}).get("children", []):
                    post = child.get("data", {})
                    img_url = post.get("url_overridden_by_dest") or post.get("url", "")
                    if not img_url:
                        continue
                    if any(img_url.lower().endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".webp"]):
                        key = img_url
                        if key not in seen:
                            seen.add(key)
                            results.append({
                                "url": img_url,
                                "title": post.get("title", ""),
                                "source": f"r/{sub}",
                                "width": post.get("thumbnail_width"),
                                "height": post.get("thumbnail_height"),
                            })
            except Exception:
                continue
            time.sleep(self.rate_limit_sec)

        save_cache(self.source, query, results)
        return results[:limit]
