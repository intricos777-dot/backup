# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Billing provider factory."""
from __future__ import annotations

import os
from typing import Literal

Provider = Literal["stripe", "paypal"]

def get_billing_provider(provider: Provider | None = None) -> object:
  provider = provider or os.environ.get("SEN_BILLING_PROVIDER", "stripe")
  if provider == "stripe":
    from .stripe_integration import SenBilling
    return SenBilling()
  if provider == "paypal":
    from .paypal_integration import SenPayPal
    return SenPayPal()
  raise ValueError(f"unknown billing provider: {provider}")
