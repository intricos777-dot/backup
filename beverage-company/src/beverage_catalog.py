# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Beverage catalog and product management."""
from __future__ import annotations
from pathlib import Path
import json

CATALOG_PATH = Path(__file__).resolve().parent.parent / "data" / "products.json"


def load_catalog() -> dict:
    if CATALOG_PATH.exists():
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return {"categories": [], "products": []}


def list_products() -> list[dict]:
    return load_catalog().get("products", [])


def product_by_id(product_id: str) -> dict | None:
    for product in list_products():
        if product.get("id") == product_id:
            return product
    return None


def products_by_category(category: str) -> list[dict]:
    return [p for p in list_products() if p.get("category") == category]


def regional_flavors(region: str) -> list[dict]:
    return [p for p in list_products() if p.get("region") == region]
