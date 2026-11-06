# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Wallet payout reconciliation tied to polsia-cli billing."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Sequence

@dataclass
class PayoutRecord:
  payout_id: str
  provider: str
  account_id: str
  amount: float
  currency: str = "usd"
  status: str = "pending"
  created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class ReconciliationLedger:
  def __init__(self) -> None:
    self.records: list[PayoutRecord] = []

  def add(self, payout_id: str, provider: str, account_id: str, amount: float) -> PayoutRecord:
    rec = PayoutRecord(payout_id=payout_id, provider=provider, account_id=account_id, amount=amount)
    self.records.append(rec)
    return rec

  def reconcile(self, expected_total: float) -> dict:
    total = sum(r.amount for r in self.records if r.status == "paid")
    return {
      "records": len(self.records),
      "paid_total": total,
      "expected_total": expected_total,
      "delta": expected_total - total,
    }
