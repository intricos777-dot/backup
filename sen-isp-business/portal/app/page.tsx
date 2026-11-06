// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
'use client';
import { useState } from 'react';

type Plan = 'residential' | 'professional' | 'enterprise';

const PLANS: { id: Plan; price: string; features: string[] }[] = [
  { id: 'residential', price: '$10/month', features: ['Email support', 'Knowledge base', 'Standard speed'] },
  { id: 'professional', price: '$25/month', features: ['Chat support', '4h response', 'Priority speed'] },
  { id: 'enterprise', price: '$100/month', features: ['Phone support', '1h response', 'Dedicated link'] },
];

export default function Home() {
  const [plan, setPlan] = useState<Plan>('residential');
  const [email, setEmail] = useState('');
  const [result, setResult] = useState<{ stripe_checkout_url?: string; paypal_subscription_url?: string; error?: string } | null>(null);

  async function checkout() {
    setResult(null);
    const res = await fetch('/api/checkout', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ plan, email }),
    });
    const data = await res.json();
    setResult(data);
    if (data.stripe_checkout_url) window.open(data.stripe_checkout_url, '_blank');
    if (data.paypal_subscription_url) window.open(data.paypal_subscription_url, '_blank');
  }

  return (
    <main className="p-4 space-y-4">
      <h1 className="text-2xl font-bold">SEN ISP Signup</h1>
      <p className="mt-2 text-sm text-gray-600">Choose a plan and complete checkout.</p>

      <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
        {PLANS.map((p) => (
          <button
            key={p.id}
            onClick={() => setPlan(p.id)}
            className={`rounded border p-3 text-left ${plan === p.id ? 'border-black bg-gray-50' : 'border-gray-200'}`}
          >
            <div className="font-semibold">{p.id}</div>
            <div className="text-sm">{p.price}</div>
            <ul className="mt-2 list-disc text-xs text-gray-600">
              {p.features.map((f) => (
                <li key={f}>{f}</li>
              ))}
            </ul>
          </button>
        ))}
      </div>

      <input
        className="w-full rounded border p-2"
        placeholder="Email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
      />
      <button onClick={checkout} className="rounded bg-black px-4 py-2 text-white">Checkout</button>

      {result?.error && <p className="text-red-600 text-sm">{result.error}</p>}
      {result && !result.error && (
        <p className="text-xs text-gray-500">
          If checkout did not open, configure STRIPE_CHECKOUT_URL or PAYPAL_SUBSCRIPTION_URL in portal/.env.local.
        </p>
      )}
    </main>
  );
}
