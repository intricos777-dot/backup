<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Aerovora Industries — Payment & Revenue Routing

## Primary Payout Account

| Field | Value |
|-------|-------|
| **Platform** | PayPal |
| **Email** | intricos777@gmail.com |
| **Type** | Business |
| **Currency** | USD |
| **Routing Priority** | Primary (100% of proceeds) |

---

## Revenue Sources & Payout Flow

```
[Revenue Source]                → [Processor]           → [Payout Destination]
──────────────────────────────────────────────────────────────────────────────
Drone Sales (AV1-S, AV1-P, AV1-C) → Stripe             → PayPal intricos777@gmail.com
Drone-as-a-Service subscriptions  → Stripe (recurring)  → PayPal intricos777@gmail.com
Data analytics subscriptions      → Stripe (recurring)  → PayPal intricos777@gmail.com
Parts & accessories sales         → Stripe             → PayPal intricos777@gmail.com
Enterprise contracts (net-30)     → Stripe invoices    → PayPal intricos777@gmail.com
```

**Payment flow:**
1. Customer pays via Stripe Checkout (credit card, Google Pay, Apple Pay)
2. Stripe settles payment (minus 2.9% + $0.30 processing fee)
3. Stripe daily automatic payout → PayPal account `intricos777@gmail.com`
4. Funds arrive in PayPal balance for withdrawal or auto-sweep to linked bank

---

## Stripe Account

| Field | Value |
|-------|-------|
| **Account Email** | intricos777@gmail.com |
| **Account ID** | (configured in Stripe dashboard) |
| **Mode** | Test (sk_test_*) / Live (sk_live_*) |
| **Payout Method** | Auto daily → PayPal intricos777@gmail.com |
| **Statement Descriptor** | `AEROVORA*` |
| **Webhook Endpoint** | `https://api.aerovora-industries.com/webhook/stripe` |

### API Keys
API keys live in `.env` (gitignored). See `.env.example` for the template.

### Stripe Products (configured)

| SKU | Product | Price | Price ID |
|-----|---------|-------|----------|
| AV1-S | AV-1 Apis Scout Drone | $12,000 | `price_1TkwfeAF5qKRqiGoQ7kRzUvv` |
| AV1-P | AV-1 Apis Pollinator Drone | $24,000 | `price_1TkwffAF5qKRqiGoYpFNyE4K` |
| AV1-C | AV-1 Apis Complete Drone | $45,000 | `price_1TkwfgAF5qKRqiGoAdSGnImi` |
| DaaS-SCOUT | DaaS Scout | $800/mo | `price_1TkwfiAF5qKRqiGorNmHWTOP` |
| DaaS-GROWER | DaaS Grower | $1,800/mo | `price_1TkwfjAF5qKRqiGoLjcHdZsR` |
| DaaS-SWARM | DaaS Swarm | $2,500/mo | `price_1TkwfkAF5qKRqiGo1YpXvITW` |

---

## Payment Processor Configuration

### Stripe
- Payout schedule: Daily (automatic)
- Payout method: Direct to PayPal `intricos777@gmail.com`
- Statement descriptor: `AEROVORA*`
- Webhook events: `checkout.session.completed`, `payment_intent.succeeded`, `invoice.paid`

### PayPal Business Account
- **Email:** intricos777@gmail.com
- **Type:** Business
- **Allocation:** 100% of all proceeds
- **Payout currency:** USD
- **Withdrawal:** Manual or auto-sweep to linked bank

---

## Commission / Fee Structure

| Fee Type | Rate | Paid By |
|----------|------|---------|
| Stripe processing | 2.9% + $0.30 | Aerovora (deducted before payout) |
| PayPal withdrawal | Free (standard) | Aerovora |
| Cross-border fee | +1.5% if applicable | Aerovora |

---

## Auto-Routing Configuration

Configured in the Finance AI agent (Strat-Fin) and enforced in Stripe dashboard:

```json
{
  "revenue_routing": {
    "primary_destination": {
      "type": "paypal",
      "identifier": "intricos777@gmail.com",
      "allocation_pct": 100
    },
    "reserve_account": {
      "type": "paypal",
      "identifier": "intricos777@gmail.com",
      "allocation_pct": 0
    },
    "payout_schedule": "auto_daily",
    "min_payout_threshold_usd": 1.00
  },
  "stripe_account": {
    "email": "intricos777@gmail.com",
    "payout_method": "paypal",
    "payout_destination": "intricos777@gmail.com",
    "verification_status": "verified"
  }
}
```

---

## Integration Setup Checklist

- [x] Stripe account created (test mode active)
- [x] Stripe products and prices configured (6 SKUs)
- [x] Stripe webhook endpoint deployed (`/webhook/stripe`)
- [x] PayPal email `intricos777@gmail.com` set as primary payout destination
- [x] Storefront embedded Stripe Checkout with publishable key
- [ ] Upgrade Stripe to live mode for real transactions
- [ ] Verify first payout arrives in PayPal account
- [ ] Enable automatic daily payouts in Stripe dashboard
- [ ] Set up Stripe Tax for automated sales tax collection
- [ ] Configure recurring billing for DaaS subscriptions
- [ ] Add backup payout method (bank account direct)
