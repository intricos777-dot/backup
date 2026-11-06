# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Hardcoded fund routing: ONLY to owner's verified PayPal/Stripe accounts."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

@dataclass(frozen=True)
class VerifiedAccount:
  provider: Literal["paypal", "stripe"]
  account_id: str
  email: str
  currency: str = "usd"

# These are the ONLY allowed payout destinations.
# No other accounts may be added at runtime.
ALLOWED_ACCOUNTS: list[VerifiedAccount] = [
  VerifiedAccount(provider="paypal", account_id="primary-business", email="intricos777@gmail.com", currency="usd"),
  VerifiedAccount(provider="stripe", account_id="primary-business", email="intricos777@gmail.com", currency="usd"),
]

def get_allowed_accounts() -> list[VerifiedAccount]:
  return list(ALLOWED_ACCOUNTS)

def validate_payout(provider: str, account_id: str | None, email: str | None) -> VerifiedAccount:
  normalized = (provider or "").strip().lower()
  matches = [a for a in ALLOWED_ACCOUNTS if a.provider == normalized and a.email.lower() == (email or "").strip().lower()]
  if not matches:
    raise PermissionError("payout blocked: destination is not a verified owner account")
  return matches[0]
