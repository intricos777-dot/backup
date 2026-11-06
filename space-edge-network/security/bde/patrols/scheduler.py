# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""BDE patrol scheduler: periodic GitHub scans."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from security.bde.patrols.github_scanner import GitHubPatrol, ToolCandidate

@dataclass
class PatrolRun:
  query: str
  discovered: list[ToolCandidate]
  recommended: list[ToolCandidate]
  ran_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class PatrolScheduler:
  def __init__(self, store_path: str | Path | None = None) -> None:
    self.store_path = Path(store_path or Path(os.environ.get("SEN_PATROL_STORE", "/tmp/sen-patrols.json"))).expanduser().resolve()
    self.patrol = GitHubPatrol()

  def run(self, queries: Sequence[str], min_stars: int = 50) -> list[PatrolRun]:
    runs: list[PatrolRun] = []
    for q in queries:
      candidates = self.patrol.search(q, limit=20)
      recommended = self.patrol.recommend(candidates, min_stars=min_stars)
      runs.append(PatrolRun(query=q, discovered=candidates, recommended=recommended))
    self._save(runs)
    return runs

  def _save(self, runs: Sequence[PatrolRun]) -> None:
    data = []
    for run in runs:
      data.append({
        "query": run.query,
        "ran_at": run.ran_at.isoformat(),
        "recommended": [
          {"repo": c.repo, "stars": c.stars, "language": c.language, "topics": c.topics}
          for c in run.recommended
        ],
      })
    self.store_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

  def latest(self) -> list[dict]:
    if not self.store_path.exists():
      return []
    return json.loads(self.store_path.read_text(encoding="utf-8"))
