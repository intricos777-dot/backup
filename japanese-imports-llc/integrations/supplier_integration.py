# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""System integration for discovering Japanese suppliers for drone robotics and chip sets."""
from __future__ import annotations
import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

try:
    import requests
    REQUESTS_AVAILABLE = True
except Exception:
    REQUESTS_AVAILABLE = False

from integrations.supplier_registry import add_supplier, list_suppliers

SEARCH_TERMS = {
    "drone_robotics": [
        "japan drone manufacturer",
        "japan uav flight controller",
        "japan drone components",
        "japan drone esc",
        "japan drone sensors",
    ],
    "chip_sets": [
        "japan semiconductor distributor",
        "japan chipset manufacturer",
        "japan electronic components",
        "japan SoM supplier",
        "japan discrete semiconductors",
    ],
}

PUBLIC_SOURCES = [
    {
        "name": "OpenCorporates",
        "url": "https://api.opencorporates.com/v1/companies/search",
        "params": lambda q: {"q": q, "jurisdiction_code": "jp", "per_page": 5},
    },
    {
        "name": "JETRO",
        "url": "https://www.jetro.go.jp/en/search/",
        "params": lambda q: {"q": q},
    },
]

def _search_opencorporates(query: str) -> list[dict]:
    if not REQUESTS_AVAILABLE:
        return []
    results = []
    try:
        r = requests.get("https://api.opencorporates.com/v1/companies/search", params={"q": query, "jurisdiction_code": "jp", "per_page": 5}, timeout=30)
        if r.status_code == 200:
            data = r.json()
            for company in data.get("results", {}).get("companies", []):
                c = company.get("company", {})
                results.append({
                    "source": "OpenCorporates",
                    "name": c.get("name", ""),
                    "jurisdiction": c.get("jurisdiction_code", ""),
                    "company_number": c.get("company_number", ""),
                    "url": c.get("opencorporates_url", ""),
                })
    except Exception:
        pass
    return results

def discover_suppliers(category: str | None = None) -> dict:
    categories = [category] if category else list(SEARCH_TERMS.keys())
    discovered = []
    added = []
    for cat in categories:
        terms = SEARCH_TERMS.get(cat, [])
        for term in terms:
            results = _search_opencorporates(term)
            for r in results:
                r["category"] = cat
                r["discovered_at"] = datetime.now(timezone.utc).isoformat()
                discovered.append(r)
                # Add to local registry if not present
                existing = [s for s in list_suppliers(cat) if s.get("name") == r.get("name")]
                if not existing:
                    supplier = {
                        "name": r.get("name", ""),
                        "category": cat,
                        "country": "Japan",
                        "contact": "",
                        "verified": False,
                        "notes": f"Discovered via {r.get('source','')}: {r.get('url','')}",
                    }
                    add_supplier(supplier)
                    added.append(supplier)
    return {"discovered": len(discovered), "added": len(added), "items": discovered[:20]}

def sync_suppliers(items: list[dict]) -> dict:
    from integrations.supplier_sync import sync_suppliers as _sync
    return _sync(items)
