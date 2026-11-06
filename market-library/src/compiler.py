# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Compile raw market payloads into agent-ready snippets."""
from __future__ import annotations
from typing import Iterable

def snippet_from_report(report: dict, asset_class: str, topic: str | None = None) -> list[dict]:
    snippets: list[dict] = []
    base = {
        "source": report.get("source"),
        "url": report.get("url"),
        "retrieved_at": report.get("retrieved_at"),
    }
    summary = report.get("summary") or {}
    if not summary:
        return snippets
    topic = topic or asset_class
    title = base.get("source")
    content_parts = []
    for k, v in summary.items():
        content_parts.append(f"{k}: {v}")
    content = "\n".join(content_parts)
    snippets.append({
        "topic": topic,
        "title": title,
        "content": content,
        **base,
    })
    return snippets
