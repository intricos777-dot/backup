# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Analysis utilities: robust stats, consistency scoring, confidence intervals."""
from __future__ import annotations

import numpy as np
from dataclasses import dataclass
from typing import Sequence


@dataclass
class MetricSummary:
    name: str
    mean: float
    median: float
    std: float
    p05: float
    p95: float
    consistency_score: float  # 1 - CV, bounded [0,1]


def summarize(results, metric: str) -> MetricSummary:
    vals = []
    for r in results:
        outputs = r.outputs if hasattr(r, "outputs") else r["outputs"]
        vals.append(outputs.get(metric, np.nan))
    vals = np.array(vals, dtype=float)
    vals = vals[~np.isnan(vals)]
    if len(vals) == 0:
        return MetricSummary(name=metric, mean=np.nan, median=np.nan, std=np.nan, p05=np.nan, p95=np.nan, consistency_score=0.0)
    mean_abs = np.abs(vals).mean()
    cv = float(vals.std(ddof=1) / mean_abs) if mean_abs > 0 else 0.0
    return MetricSummary(
        name=metric,
        mean=float(vals.mean()),
        median=float(np.median(vals)),
        std=float(vals.std(ddof=1)) if len(vals) > 1 else 0.0,
        p05=float(np.percentile(vals, 5)),
        p95=float(np.percentile(vals, 95)),
        consistency_score=float(max(0.0, min(1.0, 1.0 - cv))),
    )


def rank_policies(results: Sequence[dict[str, Any]], primary_metric: str, secondary_metric: str | None = None) -> list[tuple[dict, float]]:
    summaries = {}
    for r in results:
        key = r["inputs"]
        summaries.setdefault(tuple(sorted(key.items())), []).append(r["outputs"].get(primary_metric, np.nan))
    scored = []
    for key, series in summaries.items():
        arr = np.array(series, dtype=float)
        arr = arr[~np.isnan(arr)]
        if len(arr) == 0:
            continue
        score = float(arr.mean())
        if secondary_metric:
            s_vals = np.array([r["outputs"].get(secondary_metric, np.nan) for r in results if tuple(sorted(r["inputs"].items())) == key], dtype=float)
            s_vals = s_vals[~np.isnan(s_vals)]
            score = score / (float(s_vals.mean()) + 1e-9)
        scored.append((dict(key), score))
    return sorted(scored, key=lambda x: x[1], reverse=True)
