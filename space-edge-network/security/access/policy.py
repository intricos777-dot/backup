# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Access control policy for satellite chain operations."""
from __future__ import annotations

from typing import Literal

Role = Literal["admin", "operator", "viewer", "drone", "satellite"]

class AccessPolicy:
  def __init__(self) -> None:
    self._roles: dict[Role, set[str]] = {
      "admin": {"*"},
      "operator": {"satellite.read", "satellite.write", "ground.read", "missions.read", "missions.write"},
      "viewer": {"satellite.read", "ground.read", "missions.read"},
      "drone": {"missions.read", "missions.write"},
      "satellite": {"backup.read", "mining.read", "telemetry.write"},
    }

  def allowed(self, role: Role, action: str) -> bool:
    perms = self._roles.get(role, set())
    if "*" in perms:
      return True
    return action in perms
