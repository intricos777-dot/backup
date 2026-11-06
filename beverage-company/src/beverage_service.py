#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
from __future__ import annotations
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class Drink(BaseModel):
    id: str
    name: str
    category: str
    region: str
    ingredients: List[str]
    caffeine_mg: int = Field(ge=0)
    sugar_g: int = Field(ge=0)
    limited: bool = False
    game_studio: Optional[str] = None
    inspired_by: Optional[str] = None
    notes: Optional[str] = None

app = FastAPI(title="Beverage Company Catalog", version="1.1.0")
DATA = Path(__file__).resolve().parents[1] / "data" / "products.json"
_state: Dict[str, Any] = {"products": []}
if DATA.exists():
    _state = json.loads(DATA.read_text(encoding="utf-8"))

@app.get("/health")
def health():
    return {
        "ok": True,
        "service": "beverage-company",
        "products": len(_state.get("products", [])),
        "categories": _state.get("categories", []),
    }

@app.get("/drinks")
def list_drinks():
    return _state.get("products", [])

@app.get("/drinks/{drink_id}")
def get_drink(drink_id: str):
    for item in _state.get("products", []):
        if item.get("id") == drink_id:
            return item
    raise HTTPException(status_code=404, detail="Drink not found")

@app.get("/categories")
def list_categories():
    return _state.get("categories", [])

@app.post("/drinks")
def add_drink(drink: Drink):
    _state.setdefault("products", []).append(drink.dict())
    return drink

@app.get("/drinks/category/{category}")
def drinks_by_category(category: str):
    return [p for p in _state.get("products", []) if p.get("category") == category]

@app.get("/drinks/studio/{studio}")
def drinks_by_studio(studio: str):
    return [p for p in _state.get("products", []) if p.get("game_studio", "").lower() == studio.lower()]

@app.get("/drinks/limited")
def limited_drinks():
    return [p for p in _state.get("products", []) if p.get("limited")]
