#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Polsia Stripe Billing — SaaS subscription management for Polsia businesses.
"""
import os
from dataclasses import dataclass
from typing import Optional

import stripe

from polsia.config import load_config


@dataclass
class PriceConfig:
    price_id: str
    name: str
    amount_cents: int
    currency: str = "usd"
    interval: str = "month"


POLISA_PRICES = {
    "starter": PriceConfig(
        price_id=os.getenv("POLISA_PRICE_STARTER", "price_1XXXXXXXXXXXXXXXX"),
        name="Polsia Starter",
        amount_cents=4900,
        interval="month",
    ),
    "growth": PriceConfig(
        price_id=os.getenv("POLISA_PRICE_GROWTH", "price_1XXXXXXXXXXXXXXXX"),
        name="Polsia Growth",
        amount_cents=19900,
        interval="month",
    ),
    "scale": PriceConfig(
        price_id=os.getenv("POLISA_PRICE_SCALE", "price_1XXXXXXXXXXXXXXXX"),
        name="Polsia Scale",
        amount_cents=79900,
        interval="month",
    ),
}


def get_stripe_client():
    """Initialize Stripe with API key from config or env."""
    cfg = load_config()
    api_key = (
        os.getenv("STRIPE_SECRET_KEY")
        or cfg.get("integrations", {}).get("stripe", {}).get("api_key")
        or ""
    )
    if not api_key:
        raise ValueError(
            "Stripe API key not configured. Set STRIPE_SECRET_KEY env var or run "
            "`polsia set integrations.stripe.api_key sk_...`"
        )
    stripe.api_key = api_key
    return stripe


def create_checkout_session(
    price_id: str,
    customer_email: str,
    customer_name: str = "",
    mode: str = "subscription",
    success_url: str = "",
    cancel_url: str = "",
    metadata: Optional[dict] = None,
) -> stripe.checkout.Session:
    """Create a Stripe Checkout Session for Polsia subscriptions."""
    stripe_client = get_stripe_client()
    session = stripe_client.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{"price": price_id, "quantity": 1}],
        mode=mode,
        success_url=success_url or os.getenv("POLISA_SUCCESS_URL", "https://example.com/success"),
        cancel_url=cancel_url or os.getenv("POLISA_CANCEL_URL", "https://example.com/cancel"),
        customer_email=customer_email,
        metadata=metadata or {},
        subscription_data={"metadata": metadata or {}} if mode == "subscription" else None,
    )
    return session


def create_billing_portal_session(
    customer_id: str,
    return_url: str = "",
) -> stripe.billing_portal.Session:
    """Create a Stripe Billing Portal session for customer self-service."""
    stripe_client = get_stripe_client()
    session = stripe_client.billing_portal.Session.create(
        customer=customer_id,
        return_url=return_url,
    )
    return session


def list_subscriptions(
    customer_id: str = None,
    status: str = "active",
    limit: int = 10,
) -> list:
    """List subscriptions for a customer or all active subscriptions."""
    stripe_client = get_stripe_client()
    params = {"status": status, "limit": limit}
    if customer_id:
        params["customer"] = customer_id
    subs = stripe_client.Subscription.list(**params)
    return subs.data


def cancel_subscription(
    subscription_id: str,
    cancel_at_period_end: bool = True,
) -> stripe.Subscription:
    """Cancel a subscription."""
    stripe_client = get_stripe_client()
    return stripe_client.Subscription.modify(
        subscription_id,
        cancel_at_period_end=cancel_at_period_end,
    )


def get_price_id(tier: str) -> str:
    """Get Stripe Price ID for a Polsia tier."""
    return POLISA_PRICES.get(tier, POLISA_PRICES["starter"]).price_id