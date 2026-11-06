<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Billing Configuration

## Stripe
1. Log into https://dashboard.stripe.com with intricos777@gmail.com
2. Get secret key from Developers > API keys
3. Set environment variable:
   export STRIPE_SECRET_KEY="sk_live_..."
4. Or create local config file (not committed):
   SEN_BILLING_STRIPE_KEY=sk_live_...

## PayPal
1. Log into https://developer.paypal.com with intricos777@gmail.com
2. Create REST API app, get client ID + secret
3. Set environment variables:
   export PAYPAL_CLIENT_ID="..."
   export PAYPAL_CLIENT_SECRET="..."
4. Or create local config file (not committed)

## Do NOT commit keys to git.
