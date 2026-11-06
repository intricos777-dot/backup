# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local key wrapping for satellite/ground key material."""
from __future__ import annotations

import base64
import os
from typing import Final

try:
  from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except Exception:  # pragma: no cover
  AESGCM = None  # type: ignore[misc,assignment]

_KEY_ENV: Final[str] = "SEN_SECURITY_KEY"

def _get_key() -> bytes:
  raw = os.environ.get(_KEY_ENV)
  if raw:
    key = base64.b64decode(raw)
    if len(key) == 32:
      return key
  return os.urandom(32)

def wrap_secret(plaintext: str, key: bytes | None = None) -> str:
  if AESGCM is None:
    raise RuntimeError("cryptography is required for key wrapping")
  key = key or _get_key()
  nonce = os.urandom(12)
  token = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), None)
  return base64.b64encode(nonce + token).decode("ascii")

def unwrap_secret(blob: str, key: bytes | None = None) -> str:
  if AESGCM is None:
    raise RuntimeError("cryptography is required for key wrapping")
  key = key or _get_key()
  raw = base64.b64decode(blob)
  nonce, token = raw[:12], raw[12:]
  return AESGCM(key).decrypt(nonce, token, None).decode("utf-8")
