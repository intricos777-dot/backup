#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Market Scanner - aggregates public market sources into the local library.
"""
from __future__ import annotations
import sys
from pathlib import Path
from datetime import datetime
from typing import Iterable

sys.path.insert(0, str(Path(__file__).parent))
from database import init_db, upsert_source, insert_snippets
from api_clients import (
    bis_fx_triennial_2025,
    fidelity_equity_market_report_2025,
    schwab_fixed_income_outlook_2026,
    nuveen_fixed_income_weekly,
    coin_gecko_global,
    fed_stablecoins_2025,
    trm_crypto_adoption_2025,
)
from compiler import snippet_from_report

ASSET_CLASS_MAP = {
    "fx": "forex",
    "forex": "forex",
    "stocks": "stocks",
    "equities": "stocks",
    "bonds": "bonds",
    "fixed income": "bonds",
    "crypto": "crypto",
    "stablecoins": "crypto",
}

def scan(classes: Iterable[str] | None = None) -> dict:
    conn = init_db()
    summary = {}
    for raw in classes or ["forex","stocks","bonds","crypto"]:
        asset = ASSET_CLASS_MAP.get(raw.strip().lower(), raw.strip().lower())
        collectors = {
            "forex": [bis_fx_triennial_2025],
            "stocks": [fidelity_equity_market_report_2025],
            "bonds": [schwab_fixed_income_outlook_2026, nuveen_fixed_income_weekly],
            "crypto": [coin_gecko_global, fed_stablecoins_2025, trm_crypto_adoption_2025],
        }.get(asset, [])
        count = 0
        for fn in collectors:
            report = fn()
            source_id = upsert_source(conn, asset, report.get("source",""), report.get("url"), report)
            snippets = snippet_from_report(report, asset)
            if snippets:
                insert_snippets(conn, source_id, snippets)
                count += len(snippets)
        summary[asset] = count
    conn.close()
    return summary

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Market Scanner")
    parser.add_argument("--classes", nargs="*", default=["forex","stocks","bonds","crypto"])
    args = parser.parse_args()
    print("Market Scanner - Starting...")
    print("=" * 50)
    summary = scan(args.classes)
    for cls, count in summary.items():
        print(f"[{cls}] snippets added: {count}")
    print("Done.")
