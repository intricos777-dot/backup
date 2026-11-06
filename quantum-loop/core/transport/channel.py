# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Encrypted channel between loop nodes."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal

try:
  from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except Exception:  # pragma: no cover
  AESGCM = None  # type: ignore[misc,assignment]

@dataclass
class Channel:
  node_a: str
  node_b: str
  key: bytes = field(repr=False)
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
  status: Literal["open", "closed", "error"] = "open"

  def encrypt(self, plaintext: bytes) -> bytes:
    if AESGCM is None:
      raise RuntimeError("cryptography required")
    nonce = os.urandom(12)
    token = AESGCM(self.key).encrypt(nonce, plaintext, None)
    return nonce + token

  def decrypt(self, data: bytes) -> bytes:
    if AESGCM is None:
      raise RuntimeError("cryptography required")
    nonce, token = data[:12], data[12:]
    return AESGCM(self.key).decrypt(nonce, token, None)
