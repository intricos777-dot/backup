# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""LIN antimalware scanner for satellite edge nodes.

Lightweight integrity/malware checks for satellite bus software.
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

@dataclass
class LinFinding:
  path: str
  severity: str
  detail: str
  sha256: str = ""

@dataclass
class LinReport:
  scanned_paths: int
  findings: list[LinFinding] = field(default_factory=list)
  started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
  completed_at: datetime | None = None

class LinScanner:
  def __init__(self, root: str | Path | None = None) -> None:
    self.root = Path(root or Path(os.environ.get("SEN_SECURITY_ROOT", "/tmp/sen-security"))).expanduser().resolve()
    self.root.mkdir(parents=True, exist_ok=True)

  def _sha256(self, path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
      for chunk in iter(lambda: f.read(1024 * 1024), b""):
        h.update(chunk)
    return h.hexdigest()

  def scan_paths(self, paths: Sequence[str | Path]) -> LinReport:
    findings: list[LinFinding] = []
    scanned = 0
    for raw in paths:
      p = Path(raw)
      if not p.exists():
        continue
      if p.is_file():
        scanned += 1
        try:
          sha = self._sha256(p)
        except Exception as exc:
          findings.append(LinFinding(path=str(p), severity="error", detail=f"unreadable: {exc}"))
          continue
        name = p.name.lower()
        if any(name.endswith(ext) for ext in {".exe", ".dll", ".so", ".bin"}):
          findings.append(LinFinding(path=str(p), severity="info", detail="executable detected", sha256=sha))
      elif p.is_dir():
        for child in p.rglob("*"):
          if child.is_file():
            scanned += 1
            try:
              sha = self._sha256(child)
            except Exception as exc:
              findings.append(LinFinding(path=str(child), severity="error", detail=f"unreadable: {exc}"))
              continue
            if child.suffix.lower() in {".exe", ".dll", ".so", ".bin"}:
              findings.append(LinFinding(path=str(child), severity="info", detail="executable detected", sha256=sha))
    report = LinReport(scanned_paths=scanned, findings=findings)
    report.completed_at = datetime.now(timezone.utc)
    out = self.root / f"lin-{report.started_at.strftime('%Y%m%d%H%M%S')}.json"
    payload = {
      "scanned_paths": report.scanned_paths,
      "findings": [f.__dict__ for f in report.findings],
      "started_at": report.started_at.isoformat(),
      "completed_at": report.completed_at.isoformat() if report.completed_at else None,
    }
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return report
