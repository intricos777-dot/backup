# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""PayPal billing integration for SEN ISP."""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

try:
  import paypalhttp  # type: ignore[import-untyped]
except Exception:  # pragma: no cover - optional dependency
  paypalhttp = None  # type: ignore[assignment]

@dataclass
class PayPalPlan:
  id: str
  name: str
  amount: str
  currency: str = "USD"
  interval: Literal["MONTH", "YEAR"] = "MONTH"

PLANS = [
  PayPalPlan(id="residential", name="Residential", amount="10.00"),
  PayPalPlan(id="professional", name="Professional", amount="25.00"),
  PayPalPlan(id="enterprise", name="Enterprise", amount="100.00"),
]

class SenPayPal:
  def __init__(self, client_id: str | None = None, client_secret: str | None = None) -> None:
    self.client_id = client_id or os.environ.get("PAYPAL_CLIENT_ID", "")
    self.client_secret = client_secret or os.environ.get("PAYPAL_CLIENT_SECRET", "")
    if not self.client_id or not self.client_secret:
      raise RuntimeError("PayPal credentials required: set PAYPAL_CLIENT_ID and PAYPAL_CLIENT_SECRET")

  def create_subscription(self, plan_id: str, return_url: str, cancel_url: str) -> dict:
    plan = next((p for p in PLANS if p.id == plan_id), None)
    if not plan:
      raise ValueError(f"unknown plan: {plan_id}")
    # placeholder: would create PayPal subscription via REST API
    return {"plan_id": plan.id, "amount": plan.amount, "status": "pending"}

  def cancel_subscription(self, subscription_id: str) -> dict:
    return {"subscription_id": subscription_id, "status": "canceled"}
