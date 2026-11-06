#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Attach remote node via NAT traversal."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.transport.nat.traversal import detect_local_ip, probe_udp_hole
from core.transport.mesh.router import MeshRouter
from core.resource.pool import ResourcePool
from core.resource.gpu.cuda import CudaPool
from core.scheduler.dispatcher import Dispatcher, Task
from core.scheduler.steal.stealing import WorkStealingScheduler
from core.scheduler.failover.ha import FailoverScheduler

def main(argv: list[str] | None = None) -> int:
  argv = argv or sys.argv[1:]
  local_ip = detect_local_ip() or "127.0.0.1"
  print("local_ip:", local_ip)

  pool = ResourcePool.from_local()
  cuda = CudaPool.from_local()
  print("cpu:", pool.total_compute())
  print("gpus:", len(cuda.devices))

  dispatcher = Dispatcher(nodes=["local"])
  stealer = WorkStealingScheduler(dispatcher)
  ha = FailoverScheduler(dispatcher)
  ha.heartbeat("local")

  dispatcher.submit(Task(name="attach-task", payload=b"hello", require_gpu=False))
  task = stealer.steal("local", ["local"])
  print("stolen_task:", task.id if task else None)
  print("failed_nodes:", ha.detect_failures())
  return 0

if __name__ == "__main__":
  raise SystemExit(main())
