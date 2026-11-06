<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Operations

## Onboarding
1. Customer signs up via web/app
2. Billing activated via Stripe/PayPal checkout
3. Edge client provisioned with config
4. Auto-connect on first boot/connection loss

## Checkout Links
- Stripe checkout: use `billing/stripe_integration.py` `create_checkout(plan_id, customer_email)`
- PayPal subscription: use `billing/paypal_integration.py` `create_subscription(plan_id, return_url, cancel_url)`
- Plans:
  - residential: $10/month
  - professional: $25/month
  - enterprise: $100/month

## Support Tiers
- Residential: email + knowledge base
- Professional: email + chat, 4h response
- Enterprise: phone + dedicated contact, 1h response

## NOC
- Global status page
- Incident response playbooks
- Escalation to ground station partners
