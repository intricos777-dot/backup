# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Node identity and discovery for the quantum loop fabric."""
from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Sequence

@dataclass
class NodeIdentity:
  node_id: str
  hostname: str
  ip_addresses: list[str]
  cpu_cores: int
  gpu_count: int
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

  @staticmethod
  def generate_id(hostname: str, secret: bytes | None = None) -> str:
    secret = secret or os.urandom(32)
    return hmac.new(secret, hostname.encode("utf-8"), hashlib.sha256).hexdigest()[:16]
