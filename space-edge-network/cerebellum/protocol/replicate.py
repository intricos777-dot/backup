# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Replicate agents across satellite chain nodes."""
from __future__ import annotations

from typing import Sequence

def replicate(agent: "AgentPackage", nodes: Sequence["NodeRuntime"]) -> list[str]:
  installed: list[str] = []
  for node in nodes:
    node.install(agent)
    installed.append(node.node_id)
  return installed
