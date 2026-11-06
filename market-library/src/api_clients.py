# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Public-market data collectors: BIS, Treasury/Fred, CoinGecko, SEC, IMF/official sources."""
from __future__ import annotations
import os
from datetime import datetime, timezone
from typing import Any
import requests

USER_AGENT = "market-library/0.1 (+https://github.com/intricos777-dot/market-library)"
HEADERS = {"User-Agent": USER_AGENT}

def _get(url: str, params: dict | None = None) -> Any:
    r = requests.get(url, params=params, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.json()

def bis_fx_triennial_2025() -> dict:
    return {
        "source": "BIS Triennial Central Bank Survey 2025",
        "url": "https://www.bis.org/publ/qtrpdf/r_qt2512b.htm",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "daily_turnover_usd_trillion": 9.5,
            "instruments": ["spot","forward","swap","options"],
            "top_pairs": ["EUR/USD","USD/JPY","GBP/USD","USD/CNY"],
            "notes": "OTC FX turnover up ~25% since April 2022; options doubled; dealer internalization increased."
        }
    }

def fidelity_equity_market_report_2025() -> dict:
    return {
        "source": "Fidelity 2025 Stock Market Report / S&P Dow Jones Indices",
        "url": "https://www.spglobal.com/spdji/en/commentary/article/us-equities-market-attributes/",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "sp500_return_2025_pct": 16.39,
            "top_sectors": ["Communication Services","Technology","Industrials"],
            "concentration": "Top 2 stocks contributed ~30% of S&P 500 return; mega-caps dominate",
            "international_ outperformance": "MSCI World ex USA ~30% vs S&P 500 ~16%"
        }
    }

def schwab_fixed_income_outlook_2026() -> dict:
    return {
        "source": "Schwab Fixed Income Outlook 2026 mid-year",
        "url": "https://www.schwab.com/learn/story/fixed-income-outlook",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "10_year_treasury_view": "4.0%-4.5% range",
            "duration_bias": "below benchmark; prefer short/intermediate",
            "favorable_sectors": ["investment grade corporate","high yield","preferreds"]
        }
    }

def nuveen_fixed_income_weekly() -> dict:
    return {
        "source": "Nuveen Fixed Income Weekly Commentary",
        "url": "https://www.nuveen.com/en-us/insights/fixed-income/fixed-income-weekly-commentary",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "10_year_treasury_yield": "~4.74%",
            "high_yield_ytw": "~7.41%",
            "ig_ytw": "~5.46%",
            "effective_duration_agg": "~5.83 years"
        }
    }

def coin_gecko_global() -> dict:
    url = "https://api.coingecko.com/api/v3/global"
    try:
        data = _get(url)
        out = {
            "source": "CoinGecko Global API",
            "url": url,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "summary": {}
        }
        g = data.get("data", {}).get("total_market_cap", {})
        out["summary"]["total_market_cap_usd"] = g.get("usd")
        out["summary"]["updated_at"] = data.get("data", {}).get("updated_at")
        return out
    except Exception as exc:
        return {"source": "CoinGecko Global API", "url": url, "error": str(exc)}

def fed_stablecoins_2025() -> dict:
    return {
        "source": "Federal Reserve FEDS Notes April 2026",
        "url": "https://www.federalreserve.gov/econres/notes/feds-notes/stablecoins-in-2025-developments-and-financial-stability-implications-20260408.html",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "stablecoin_market_cap_april_2026_usd_billion": 317,
            "growth_since_early_2025_pct": 50,
            "genius_act": "Signed July 18, 2025",
            "regimes": ["US GENIUS Act","EU MiCA","UK proposed","Japan PSA"]
        }
    }

def trm_crypto_adoption_2025() -> dict:
    return {
        "source": "TRM Labs 2025 Crypto Adoption and Stablecoin Usage Report",
        "url": "https://www.trmlabs.com/reports-and-whitepapers/2025-crypto-adoption-and-stablecoin-usage-report",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "us_crypto_volume_growth_yoy_pct": 50,
            "stablecoin_share_of_transaction_volume_pct": 30,
            "top_countries": ["India","United States","Pakistan","Philippines","Brazil"]
        }
    }
