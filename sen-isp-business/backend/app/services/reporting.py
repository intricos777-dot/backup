# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Automated reconciliation reports."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from app.services.reconciliation import ReconciliationLedger, PayoutRecord

class ReconciliationReporter:
  def __init__(self, output_dir: str | None = None) -> None:
    self.output_dir = Path(output_dir or os.environ.get("SEN_RECONCILIATION_DIR", "/tmp/sen-reconciliation")).expanduser().resolve()
    self.output_dir.mkdir(parents=True, exist_ok=True)

  def generate_report(self, ledger: ReconciliationLedger, expected_total: float) -> dict:
    rec = ledger.reconcile(expected_total)
    report = {
      "generated_at": datetime.now(timezone.utc).isoformat(),
      "records": rec["records"],
      "paid_total": rec["paid_total"],
      "expected_total": rec["expected_total"],
      "delta": rec["delta"],
      "status": "balanced" if abs(rec["delta"]) < 1e-6 else "delta",
    }
    out = self.output_dir / f"reconciliation-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
