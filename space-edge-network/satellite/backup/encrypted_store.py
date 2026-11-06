# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Satellite-side encrypted backup store.

Writes chunks to local persistent cache with per-chunk AES-GCM encryption.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import BinaryIO

try:
  from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except Exception:  # pragma: no cover - optional hardened crypto
  AESGCM = None  # type: ignore[misc,assignment]


@dataclass
class BackupChunk:
  chunk_id: str
  satellite_id: str
  path: str
  size_bytes: int
  nonce: bytes
  created_at: datetime

class EncryptedBackupStore:
  def __init__(self, root: str | Path | None = None, key: bytes | None = None) -> None:
    self.root = Path(root or Path(os.environ.get("SEN_BACKUP_DIR", "/tmp/sen-backups"))).expanduser().resolve()
    self.key = key or os.urandom(32)
    self.root.mkdir(parents=True, exist_ok=True)

  def _chunk_path(self, chunk_id: str, satellite_id: str) -> Path:
    safe_sat = "".join(ch.lower() if ch.isalnum() else "_" for ch in (satellite_id or "unknown"))[:48]
    return self.root / safe_sat / f"{chunk_id}.enc"

  def store(self, chunk_id: str, satellite_id: str, data: bytes) -> BackupChunk:
    if AESGCM is None:
      raise RuntimeError("cryptography is required for encrypted backups")
    path = self._chunk_path(chunk_id, satellite_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    nonce = os.urandom(12)
    encrypted = AESGCM(self.key).encrypt(nonce, data, None)
    path.write_bytes(nonce + encrypted)
    return BackupChunk(chunk_id=chunk_id, satellite_id=satellite_id, path=str(path), size_bytes=len(data), nonce=nonce, created_at=datetime.now(timezone.utc))

  def load(self, chunk_id: str, satellite_id: str) -> bytes | None:
    if AESGCM is None:
      return None
    path = self._chunk_path(chunk_id, satellite_id)
    if not path.exists():
      return None
    blob = path.read_bytes()
    nonce, encrypted = blob[:12], blob[12:]
    try:
      return AESGCM(self.key).decrypt(nonce, encrypted, None)
    except Exception:
      return None
