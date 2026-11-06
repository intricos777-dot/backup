# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Hardening rules for satellite chain operations."""
from __future__ import annotations

from typing import Sequence

def validate_chain_links(satellites, chain_id: str) -> list[str]:
  chain = [s for s in satellites if getattr(s, "chain_id", None) == chain_id]
  issues: list[str] = []
  if not chain:
    issues.append("chain_empty")
  statuses = {getattr(s, "status", "unknown") for s in chain}
  if "decommissioned" in statuses:
    issues.append("decommissioned_in_chain")
  return issues

def quarantine_rule(event_severity: str, repeat_count: int) -> bool:
  return event_severity in {"critical", "high"} and repeat_count >= 3
