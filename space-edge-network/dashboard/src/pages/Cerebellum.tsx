// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { listCerebellumNodes, registerCerebellumNode } from '../services/api/space-edge';

export function CerebellumPage() {
  const nodes = useQuery({ queryKey: ['cerebellum'], queryFn: () => listCerebellumNodes() });
  const qc = useQueryClient();
  const addNode = useMutation({
    mutationFn: (node) => registerCerebellumNode(node),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['cerebellum'] }),
  });

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Cerebellum Node Network</h1>
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 text-xs text-gray-300">
        <div className="mb-2 text-sm text-gray-400">Localized AI agent nodes on the satellite chain</div>
        <div className="mb-2 grid grid-cols-1 gap-2 md:grid-cols-2">
          {(nodes.data || []).map((n) => (
            <div key={n.node_id} className="rounded border border-gray-800 p-2">
              <div className="font-medium">{n.node_id}</div>
              <div>Satellite: {n.satellite_id}</div>
              <div>Chain: {n.chain_id}</div>
              <div>Status: {n.status}</div>
              <div>Agents: {n.loaded_agents.join(', ') || 'none'}</div>
            </div>
          ))}
          {!nodes.data?.length && <div className="text-xs text-gray-500">No cerebellum nodes registered.</div>}
        </div>
        <button onClick={() => addNode.mutateAsync({ node_id: 'demo-1', satellite_id: 'sat-1', chain_id: 'chain-a', status: 'online', loaded_agents: ['search-agent'] })} className="rounded bg-blue-700 px-3 py-1 text-white">Register Demo Node</button>
      </div>
    </div>
  );
}
