# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""BDE patrol: scan GitHub for useful open-source tools to integrate."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Sequence

try:
  import requests  # type: ignore[import-untyped]
except Exception:  # pragma: no cover - optional dep
  requests = None  # type: ignore[assignment, misc]

@dataclass
class ToolCandidate:
  repo: str
  description: str
  stars: int
  language: str
  topics: list[str] = field(default_factory=list)
  discovered_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class GitHubPatrol:
  def __init__(self, token: str | None = None) -> None:
    self.token = token or os.environ.get("GITHUB_TOKEN", "")
    self.headers = {"Accept": "application/vnd.github+json"}
    if self.token:
      self.headers["Authorization"] = f"Bearer {self.token}"

  def search(self, query: str, limit: int = 20) -> list[ToolCandidate]:
    if requests is None:
      raise RuntimeError("requests package required for GitHub scanning")
    results: list[ToolCandidate] = []
    params = {"q": query, "sort": "stars", "order": "desc", "per_page": max(1, min(limit, 100))}
    r = requests.get("https://api.github.com/search/repositories", headers=self.headers, params=params, timeout=30)
    if r.status_code != 200:
      return results
    for item in r.json().get("items", [])[:limit]:
      results.append(ToolCandidate(
        repo=item.get("full_name", ""),
        description=item.get("description") or "",
        stars=int(item.get("stargazers_count") or 0),
        language=item.get("language") or "",
        topics=item.get("topics") or [],
      ))
    return results

  def recommend(self, candidates: Sequence[ToolCandidate], min_stars: int = 50) -> list[ToolCandidate]:
    return [c for c in candidates if c.stars >= min_stars]
