#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Quantum loop local agent."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.transport.node import NodeIdentity
from core.resource.pool import ResourcePool
from core.scheduler.dispatcher import Dispatcher, Task

def main(argv: list[str] | None = None) -> int:
  argv = argv or sys.argv[1:]
  identity = NodeIdentity(node_id="local", hostname="localhost", ip_addresses=["127.0.0.1"], cpu_cores=1)
  pool = ResourcePool.from_local()
  print("node:", identity.node_id, identity.hostname)
  print("resources:", pool.total_compute())
  dispatcher = Dispatcher(nodes=[identity.node_id])
  dispatcher.submit(Task(name="local-task", payload=b"hello"))
  task = dispatcher.next(identity.node_id)
  print("task:", task.id if task else None)
  return 0

if __name__ == "__main__":
  raise SystemExit(main())
