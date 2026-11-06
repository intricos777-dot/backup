# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Task dispatcher across loop nodes."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field, field
from datetime import datetime, timezone
from typing import Sequence

@dataclass
class Task:
  id: str = field(default_factory=lambda: str(uuid.uuid4()))
  name: str = ""
  payload: bytes = b""
  require_gpu: bool = False
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

@dataclass
class Dispatcher:
  nodes: list[str] = field(default_factory=list)
  pending: list[Task] = field(default_factory=list)

  def submit(self, task: Task) -> None:
    self.pending.append(task)

  def next(self, node_id: str) -> Task | None:
    for task in self.pending:
      if not task.require_gpu:
        self.pending.remove(task)
        return task
    return None
