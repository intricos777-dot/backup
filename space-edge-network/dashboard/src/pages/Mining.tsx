// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery } from '@tanstack/react-query';
import { listMiners } from '../services/api/space-edge';

export function MiningPage() {
  const miners = useQuery({ queryKey: ['miners'], queryFn: () => listMiners() });

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Mining</h1>
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 text-xs text-gray-300">
        <div className="mb-2 text-sm text-gray-400">CPU/GPU miner wallet config</div>
        {(miners.data || []).map((m) => (
          <div key={m.coin + ':' + m.wallet} className="mb-2 rounded border border-gray-800 p-2">
            <div className="font-medium">{m.coin} — {m.wallet}</div>
            <div>Worker: {m.worker || 'default'}</div>
            {m.pool_url && <div>Pool: {m.pool_url}</div>}
          </div>
        ))}
        {!miners.data?.length && <div className="text-xs text-gray-500">No miner wallets configured.</div>}
      </div>
    </div>
  );
}
