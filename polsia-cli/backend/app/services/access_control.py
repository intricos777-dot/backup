# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Access control: block unauthorized developer/system access."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Sequence

@dataclass
class AccessContext:
  principal: str
  action: str
  resource: str
  allowed: bool
  reason: str
  timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class PolsiaAccessPolicy:
  def __init__(self, allowed_principals: Sequence[str] | None = None) -> None:
    self.allowed_principals = set(allowed_principals or [os.environ.get("POLSIA_OWNER_PRINCIPAL", "owner")])

  def allowed(self, principal: str, action: str, resource: str) -> bool:
    if principal not in self.allowed_principals:
      return False
    return True

  def audit(self, principal: str, action: str, resource: str) -> AccessContext:
    ok = self.allowed(principal, action, resource)
    return AccessContext(principal=principal, action=action, resource=resource, allowed=ok, reason="allowed" if ok else "unauthorized dev access denied")
