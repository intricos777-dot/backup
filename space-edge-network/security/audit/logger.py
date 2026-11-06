# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Audit logger for security-relevant actions."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

@dataclass
class AuditRecord:
  actor: str
  action: str
  target: str
  outcome: Literal["success", "failure", "denied"]
  detail: str = ""
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class AuditLogger:
  def __init__(self, root: str | Path | None = None) -> None:
    self.root = Path(root or Path(os.environ.get("SEN_AUDIT_DIR", "/tmp/sen-audit"))).expanduser().resolve()
    self.root.mkdir(parents=True, exist_ok=True)
    self._records: list[AuditRecord] = []

  def log(self, actor: str, action: str, target: str, outcome: Literal["success", "failure", "denied"], detail: str = "") -> AuditRecord:
    rec = AuditRecord(actor=actor, action=action, target=target, outcome=outcome, detail=detail)
    self._records.append(rec)
    out = self.root / f"audit-{rec.created_at.strftime('%Y%m%d%H%M%S')}-{actor}.json"
    out.write_text(json.dumps({
      "actor": rec.actor,
      "action": rec.action,
      "target": rec.target,
      "outcome": rec.outcome,
      "detail": rec.detail,
      "created_at": rec.created_at.isoformat(),
    }, indent=2), encoding="utf-8")
    return rec
