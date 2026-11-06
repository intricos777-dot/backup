# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Stripe billing integration for SEN ISP."""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

try:
  import stripe
except Exception:  # pragma: no cover - optional dependency
  stripe = None  # type: ignore[assignment]

@dataclass
class Plan:
  id: str
  name: str
  price_cents: int
  interval: Literal["month", "year"]
  features: list[str] | None = None

PLANS = [
  Plan(id="residential", name="Residential", price_cents=1000, interval="month", features=["25 Mbps", "auto-failover"]),
  Plan(id="professional", name="Professional", price_cents=2500, interval="month", features=["100 Mbps", "static IP"]),
  Plan(id="enterprise", name="Enterprise", price_cents=10000, interval="month", features=["1 Gbps", "SLA"]),
]

class SenBilling:
  def __init__(self, api_key: str | None = None) -> None:
    if stripe is None:
      raise RuntimeError("stripe package required")
    self.api_key = api_key or os.environ.get("STRIPE_SECRET_KEY", "")
    stripe.api_key = self.api_key

  def create_checkout(self, plan_id: str, customer_email: str) -> dict:
    plan = next((p for p in PLANS if p.id == plan_id), None)
    if not plan:
      raise ValueError(f"unknown plan: {plan_id}")
    # placeholder: would create Stripe checkout session
    return {"plan_id": plan.id, "price_cents": plan.price_cents, "customer_email": customer_email}

  def cancel_subscription(self, subscription_id: str) -> dict:
    # placeholder: cancel at period end
    return {"subscription_id": subscription_id, "status": "canceled"}
