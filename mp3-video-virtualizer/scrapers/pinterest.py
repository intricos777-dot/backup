# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Pinterest image scraper (public pages only, no API key)."""
from __future__ import annotations
import json
import time
import re
import urllib.parse
import urllib.request
from typing import List, Dict, Any
from .base import ImageScraper, load_cache, save_cache


class PinterestScraper(ImageScraper):
    source = "pinterest"
    rate_limit_sec = 4

    def search(self, query: str, limit: int = 30) -> List[Dict[str, Any]]:
        cached = load_cache(self.source, query)
        if cached is not None:
            return cached[:limit]

        q = urllib.parse.quote(query)
        url = f"https://www.pinterest.com/search/pins/?q={q}&rs=typed"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"})
        results: List[Dict[str, Any]] = []
        seen = set()

        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                html = r.read().decode("utf-8", errors="ignore")
            # Try to extract image URLs from Pinterest's page data
            # Pinterest loads images in srcset and og:image tags
            patterns = [
                r'https://i\.pinimg\.com/[^\s"\'<>]+\.(jpg|jpeg|png|webp)',
                r'"url":"(https://i\.pinimg\.com/[^"]+)"',
                r'srcset="([^"]*https://i\.pinimg\.com/[^"]+)"',
            ]
            for pat in patterns:
                matches = re.findall(pat, html)
                for m in matches:
                    img = m if isinstance(m, str) else m
                    img = img.split(" ")[0].split(",")[-1].strip()
                    if img not in seen and img.endswith((".jpg", ".jpeg", ".png", ".webp")):
                        seen.add(img)
                        results.append({
                            "url": img,
                            "title": f"Pinterest: {query}",
                            "source": "pinterest",
                            "width": None,
                            "height": None,
                        })
                    if len(results) >= limit:
                        break
                if len(results) >= limit:
                    break
        except Exception:
            pass

        time.sleep(self.rate_limit_sec)
        save_cache(self.source, query, results)
        return results[:limit]
