# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Offline-first web search fallback."""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Sequence

@dataclass
class WebResult:
  title: str
  url: str
  snippet: str

class WebSearch:
  def __init__(self, engine: str | None = None) -> None:
    self.engine = engine or os.environ.get("LSS_WEB_ENGINE", "offline")

  def search(self, query: str, limit: int = 5) -> list[WebResult]:
    if self.engine == "offline":
      return []
    return []
