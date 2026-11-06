# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Cerebellum mesh discovery: find nearby nodes in the satellite chain."""
from __future__ import annotations

from typing import Sequence

def discover(chain_id: str, nodes: Sequence["NodeRuntime"], max_hops: int = 3) -> list["NodeRuntime"]:
  return [n for n in nodes if n.chain_id == chain_id][: max_hops * 3]
