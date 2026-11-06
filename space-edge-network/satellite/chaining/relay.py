# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Satellite chain relay: route backup/mining telemetry across chain_id links."""
from __future__ import annotations

from typing import Sequence

def next_hop(chain_id: str, satellites, target: str | None = None) -> str | None:
  chain = [s for s in satellites if getattr(s, "chain_id", None) == chain_id]
  if not chain:
    return None
  if target:
    for sat in chain:
      if sat.id == target:
        return sat.id
  return chain[0].id
