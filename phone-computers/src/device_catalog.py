# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Device catalog for phone-computers."""
from __future__ import annotations
from pathlib import Path
import json

SPECS_PATH = Path(__file__).resolve().parent.parent / "data" / "specs.json"


def load_specs() -> dict:
    if SPECS_PATH.exists():
        return json.loads(SPECS_PATH.read_text(encoding="utf-8"))
    return {"models": []}


def list_models() -> list[dict]:
    return load_specs().get("models", [])


def model_by_id(model_id: str) -> dict | None:
    for model in list_models():
        if model.get("id") == model_id:
            return model
    return None


def flagship_model() -> dict | None:
    models = list_models()
    return max(models, key=lambda m: m.get("price_usd", 0)) if models else None
