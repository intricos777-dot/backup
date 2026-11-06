# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Experiment analysis + ranking helpers."""
from __future__ import annotations

import numpy as np
from typing import Sequence


def summarize(results: Sequence[dict], metric: str) -> dict:
    vals = []
    for r in results:
        v = r.outputs.get(metric) if hasattr(r, "outputs") else r.get(metric)
        vals.append(v)
    vals = np.array(vs := [v for v in vals if v is not None], dtype=float)
    if len(vals) == 0:
        return {"mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0}
    return {
        "mean": float(vals.mean()),
        "std": float(vals.std(ddof=1)) if len(vals) > 1 else 0.0,
        "min": float(vals.min()),
        "max": float(vals.max()),
    }


def rank_policies(results: Sequence[dict], primary: str, secondary: str | None = None) -> list[tuple[dict, float]]:
    seen = {}
    for r in results:
        key = tuple(sorted(r.inputs.items()))
        seen.setdefault(key, []).append(r.outputs.get(primary))
    scored = []
    for key, series in seen.items():
        arr = np.array([x for x in series if x is not None], dtype=float)
        score = float(arr.mean())
        scored.append((dict(key), score))
    return sorted(scored, key=lambda x: x[1], reverse=True)
