// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { NextResponse } from 'next/server';

export const runtime = 'nodejs';

export async function POST(req: Request) {
  const body = await req.json();
  const plan = String(body.plan || 'residential');
  const email = String(body.email || '');
  if (!email || !/^[^@]+@[^@]+\.[^@]+$/.test(email)) {
    return NextResponse.json({ error: 'valid email required' }, { status: 400 });
  }

  const stripeUrl = process.env.STRIPE_CHECKOUT_URL || '';
  const paypalUrl = process.env.PAYPAL_SUBSCRIPTION_URL || '';

  // If live URLs are configured, use them. Otherwise return placeholders.
  const checkout = {
    plan,
    email,
    stripe_checkout_url: stripeUrl || `https://buy.stripe.com/test_placeholder?plan=${encodeURIComponent(plan)}`,
    paypal_subscription_url: paypalUrl || `https://www.paypal.com/webapps/billing/subscriptions?plan=${encodeURIComponent(plan)}`,
  };

  return NextResponse.json(checkout);
}
