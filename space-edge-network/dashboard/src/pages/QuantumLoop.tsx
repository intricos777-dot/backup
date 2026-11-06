// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { listQuantumNodes, attachQuantumNode, detachQuantumNode } from '../services/api/space-edge';

export function QuantumLoopPage() {
  const nodes = useQuery({ queryKey: ['quantum-loop'], queryFn: () => listQuantumNodes() });
  const qc = useQueryClient();
  const attach = useMutation({ mutationFn: (nodeId: string) => attachQuantumNode(nodeId), onSuccess: () => qc.invalidateQueries({ queryKey: ['quantum-loop'] }) });
  const detach = useMutation({ mutationFn: (nodeId: string) => detachQuantumNode(nodeId), onSuccess: () => qc.invalidateQueries({ queryKey: ['quantum-loop'] }) });

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Quantum Loop</h1>
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 text-xs text-gray-300">
        <div className="mb-2 text-sm text-gray-400">Distributed CPU/GPU compute fabric</div>
        <div className="mb-2 grid grid-cols-1 gap-2 md:grid-cols-2">
          {(nodes.data || []).map((n: any) => (
            <div key={n.node_id} className="rounded border border-gray-800 p-2">
              <div className="font-medium">{n.node_id}</div>
              <div>CPU: {n.cpu_cores} | GPU: {n.gpu_count}</div>
              <div>IPs: {(n.ip_addresses || []).join(', ') || 'none'}</div>
              <div className="mt-1 space-x-2">
                <button onClick={() => attach.mutateAsync(n.node_id)} className="rounded bg-green-700 px-2 py-1 text-white">Attach</button>
                <button onClick={() => detach.mutateAsync(n.node_id)} className="rounded bg-red-700 px-2 py-1 text-white">Detach</button>
              </div>
            </div>
          ))}
          {!nodes.data?.length && <div className="text-xs text-gray-500">No nodes registered.</div>}
        </div>
      </div>
    </div>
  );
}
