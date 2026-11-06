# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Loop mesh router: choose path between nodes."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

@dataclass
class Route:
  path: list[str]
  latency_ms: float = 9999.0

class MeshRouter:
  def __init__(self, nodes: Sequence[str]) -> None:
    self.nodes = list(nodes)

  def best_route(self, src: str, dst: str) -> Route:
    if src in self.nodes and dst in self.nodes:
      return Route(path=[src, dst], latency_ms=1.0)
    return Route(path=[src, dst], latency_ms=50.0)
