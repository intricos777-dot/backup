# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Failover for loop nodes."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Sequence

from core.scheduler.dispatcher import Dispatcher, Task

@dataclass
class NodeStatus:
  node_id: str
  alive: bool = True
  last_heartbeat: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class FailoverScheduler:
  def __init__(self, dispatcher: Dispatcher) -> None:
    self.dispatcher = dispatcher
    self.nodes: dict[str, NodeStatus] = {}

  def heartbeat(self, node_id: str) -> None:
    self.nodes[node_id] = NodeStatus(node_id=node_id, alive=True)

  def detect_failures(self, timeout_seconds: float = 5.0) -> list[str]:
    now = datetime.now(timezone.utc)
    failed: list[str] = []
    for nid, status in self.nodes.items():
      if (now - status.last_heartbeat).total_seconds() > timeout_seconds:
        status.alive = False
        failed.append(nid)
    return failed

  def requeue_for_node(self, node_id: str) -> None:
    self.dispatcher.pending.append(Task(name=f"requeued-{node_id}", payload=b""))
