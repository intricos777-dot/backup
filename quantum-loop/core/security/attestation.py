# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Node attestation and auth."""
from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass, field
from typing import Sequence

@dataclass
class Attestation:
  node_id: str
  secret: bytes = field(repr=False)

  def sign(self, message: bytes) -> str:
    return hmac.new(self.secret, message, hashlib.sha256).hexdigest()

  def verify(self, message: bytes, signature: str) -> bool:
    expected = self.sign(message)
    return hmac.compare_digest(expected, signature)
