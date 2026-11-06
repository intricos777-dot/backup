#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Market Library CLI - Forex, Stocks, Bonds, Crypto research tool.
Compiles public data into a local searchable library for AI agents.
"""
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from database import init_db, upsert_source, insert_snippets, search_snippets, log_search, get_stats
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

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

console = Console() if RICH_AVAILABLE else None

def banner():
    title = """
╔═══════════════════════════════════════════════════════════════╗
║             📈 MARKET LIBRARY - Market Research Tool 📈       ║
║      Forex | Stocks | Bonds | Crypto - Public Sources Only   ║
╚═══════════════════════════════════════════════════════════════╝"""
    if RICH_AVAILABLE:
        console.print(Panel(title.strip(), style="bold green", box=box.DOUBLE))
    else:
        print(title)

COLLECTORS = {
    "forex": [bis_fx_triennial_2025],
    "stocks": [fidelity_equity_market_report_2025],
    "bonds": [schwab_fixed_income_outlook_2026, nuveen_fixed_income_weekly],
    "crypto": [coin_gecko_global, fed_stablecoins_2025, trm_crypto_adoption_2025],
}

def collect(asset_class=None):
    conn = init_db()
    classes = [asset_class] if asset_class else list(COLLECTORS.keys())
    for cls in classes:
        for fn in COLLECTORS.get(cls, []):
            report = fn()
            source_id = upsert_source(conn, cls, report.get("source",""), report.get("url"), report)
            snippets = snippet_from_report(report, cls)
            if snippets:
                insert_snippets(conn, source_id, snippets)
            print(f"[{cls}] collected {len(snippets)} snippets from {report.get('source')}")
    conn.close()

def search(query, asset_class=None):
    conn = init_db()
    results = search_snippets(conn, query, asset_class, limit=50)
    log_search(conn, query, asset_class, len(results))
    conn.close()
    if not results:
        print("No results found.")
        return results
    if RICH_AVAILABLE:
        table = Table(title=f"Results for: {query}", box=box.ROUNDED)
        table.add_column("Asset", style="cyan")
        table.add_column("Source", style="magenta")
        table.add_column("Title", style="white", max_width=40)
        table.add_column("Snippet", style="white", max_width=60)
        for r in results:
            table.add_row(r["asset_class"], r["name"], r["title"] or "", r["content"][:120])
        console.print(table)
    else:
        for i, r in enumerate(results, 1):
            print(f"\n--- Result {i} ---")
            for k in ["asset_class","name","title","content"]:
                print(f"  {k}: {r.get(k)}")
    print(f"\nTotal: {len(results)} results")
    return results

def stats():
    conn = init_db()
    s = get_stats(conn)
    conn.close()
    if not s:
        print("No data yet. Run `marketlib.py collect` first.")
        return s
    if RICH_AVAILABLE:
        table = Table(title="Library Statistics", box=box.ROUNDED)
        table.add_column("Asset Class", style="cyan")
        table.add_column("Sources", justify="right")
        for k, v in s.items():
            table.add_row(k, str(v))
        console.print(table)
    else:
        for k, v in s.items():
            print(f"{k}: {v}")
    return s

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Market Library CLI")
    parser.add_argument("command", choices=["collect","search","stats"])
    parser.add_argument("query", nargs="?")
    parser.add_argument("--asset", choices=["forex","stocks","bonds","crypto"])
    args = parser.parse_args()
    banner()
    if args.command == "collect":
        collect(args.asset)
    elif args.command == "search":
        if not args.query:
            parser.error("search requires a query")
        search(args.query, args.asset)
    elif args.command == "stats":
        stats()

if __name__ == "__main__":
    main()
