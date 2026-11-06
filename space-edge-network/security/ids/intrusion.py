# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Satellite chain intrusion detection."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

@dataclass
class IdsEvent:
  source: str
  severity: str
  detail: str
  chain_id: str | None = None
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class ChainIds:
  def __init__(self, root: str | Path | None = None) -> None:
    self.root = Path(root or Path(os.environ.get("SEN_IDS_ROOT", "/tmp/sen-ids"))).expanduser().resolve()
    self.root.mkdir(parents=True, exist_ok=True)
    self.events: list[IdsEvent] = []

  def alert(self, source: str, severity: str, detail: str, chain_id: str | None = None) -> IdsEvent:
    ev = IdsEvent(source=source, severity=severity, detail=detail, chain_id=chain_id)
    self.events.append(ev)
    out = self.root / f"ids-{ev.created_at.strftime('%Y%m%d%H%M%S')}-{source}.json"
    out.write_text(json.dumps({
      "source": ev.source,
      "severity": ev.severity,
      "detail": ev.detail,
      "chain_id": ev.chain_id,
      "created_at": ev.created_at.isoformat(),
    }, indent=2), encoding="utf-8")
    return ev
