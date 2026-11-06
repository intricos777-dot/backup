# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Local agent archive on satellite node storage."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

@dataclass
class ArchiveEntry:
  agent_id: str
  version: str
  checksum: str
  size_bytes: int
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class AgentArchive:
  def __init__(self, root: str | Path | None = None) -> None:
    self.root = Path(root or Path(os.environ.get("SEN_CEREBELLUM_ARCHIVE", "/tmp/sen-cerebellum"))).expanduser().resolve()
    self.root.mkdir(parents=True, exist_ok=True)

  def put(self, entry: ArchiveEntry) -> None:
    out = self.root / f"{entry.agent_id}-{entry.version}.json"
    out.write_text(json.dumps({
      "agent_id": entry.agent_id,
      "version": entry.version,
      "checksum": entry.checksum,
      "size_bytes": entry.size_bytes,
      "created_at": entry.created_at.isoformat(),
    }, indent=2), encoding="utf-8")

  def list(self) -> list[ArchiveEntry]:
    entries: list[ArchiveEntry] = []
    for p in self.root.glob("*.json"):
      try:
        data = json.loads(p.read_text(encoding="utf-8"))
        entries.append(ArchiveEntry(
          agent_id=data["agent_id"],
          version=data["version"],
          checksum=data["checksum"],
          size_bytes=int(data["size_bytes"]),
          created_at=datetime.fromisoformat(data["created_at"]),
        ))
      except Exception:
        pass
    return entries
