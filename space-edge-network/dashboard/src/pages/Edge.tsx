// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getEdgeStatus, connectEdge, disconnectEdge } from '../services/api/space-edge';

export function EdgePage() {
  const edge = useQuery({ queryKey: ['edge'], queryFn: getEdgeStatus });
  const qc = useQueryClient();
  const connect = useMutation({ mutationFn: connectEdge, onSuccess: () => qc.invalidateQueries({ queryKey: ['edge'] }) });
  const disconnect = useMutation({ mutationFn: disconnectEdge, onSuccess: () => qc.invalidateQueries({ queryKey: ['edge'] }) });

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Edge Status</h1>
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 text-xs text-gray-300">
        <div>Status: {edge.data?.status || 'loading...'}</div>
        <div>Uplink: {edge.data?.uplink || 'none'}</div>
        <div>Chain: {edge.data?.chain_id || 'none'}</div>
        <div className="mt-2 space-x-2">
          <button onClick={() => connect.mutateAsync()} className="rounded bg-green-700 px-3 py-1 text-white">Connect</button>
          <button onClick={() => disconnect.mutateAsync()} className="rounded bg-red-700 px-3 py-1 text-white">Disconnect</button>
        </div>
      </div>
    </div>
  );
}
