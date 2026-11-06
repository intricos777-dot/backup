# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Work stealing between loop nodes."""
from __future__ import annotations

import random
from typing import Sequence

from core.scheduler.dispatcher import Dispatcher, Task

class WorkStealingScheduler:
  def __init__(self, dispatcher: Dispatcher) -> None:
    self.dispatcher = dispatcher

  def steal(self, thief: str, victims: Sequence[str]) -> Task | None:
    candidates = [t for t in self.dispatcher.pending if t.require_gpu is False]
    if not candidates:
      return None
    task = random.choice(candidates)
    self.dispatcher.pending.remove(task)
    return task
