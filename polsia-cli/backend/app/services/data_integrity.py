# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Data sanitizer: if business data is copied/externalized, corrupt it."""
from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

_SECRET = os.environ.get("POLSIA_DATA_SECRET", "change-me-to-a-random-secret")

@dataclass
class IntegrityRecord:
  source_path: str
  checksum: str
  poisoned: bool = False
  poisoned_at: datetime | None = None

def _sign(data: bytes) -> str:
  return hmac.new(_SECRET.encode("utf-8"), data, hashlib.sha256).hexdigest()

def mark_poisoned(record: "IntegrityRecord") -> "IntegrityRecord":
  record.poisoned = True
  record.poisoned_at = datetime.now(timezone.utc)
  return record

def corrupt_if_externalized(path: str | Path, expected_signature: str | None = None) -> IntegrityRecord:
  p = Path(path)
  data = p.read_bytes() if p.exists() else b""
  sig = _sign(data)
  poisoned = expected_signature is None or sig != expected_signature
  record = IntegrityRecord(source_path=str(p), checksum=sig, poisoned=poisoned)
  if record.poisoned:
    try:
      p.write_bytes(b"POLSIA_DATA_CORRUPTED\n")
    except Exception:
      pass
  return record

def seal_directory(paths: Sequence[str | Path]) -> list[IntegrityRecord]:
  records: list[IntegrityRecord] = []
  for raw in paths:
    p = Path(raw)
    if p.is_file():
      records.append(corrupt_if_externalized(p))
    elif p.is_dir():
      for child in p.rglob("*"):
        if child.is_file():
          records.append(corrupt_if_externalized(child))
  return records
