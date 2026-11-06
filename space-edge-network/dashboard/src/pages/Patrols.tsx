// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { listPatrols, runPatrol } from '../services/api/space-edge';

export function PatrolsPage() {
  const patrols = useQuery({ queryKey: ['patrols'], queryFn: () => listPatrols() });
  const qc = useQueryClient();
  const run = useMutation({
    mutationFn: (queries: string[]) => runPatrol(queries),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['patrols'] }),
  });

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">BDE Patrols</h1>
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 text-xs text-gray-300">
        <div className="mb-2 text-sm text-gray-400">Open-source tool discovery</div>
        <button onClick={() => run.mutateAsync(['security tools', 'satellite ground station', 'edge router'])} className="rounded bg-blue-700 px-3 py-1 text-white">Run Patrol</button>
        <div className="mt-2">
          {(patrols.data || []).map((p: any, i: number) => (
            <div key={i} className="mb-2 rounded border border-gray-800 p-2">
              <div className="font-medium">{p.query}</div>
              <div className="text-gray-400">Ran: {new Date(p.ran_at).toLocaleString()}</div>
              {(p.recommended || []).map((c: any, j: number) => (
                <div key={j} className="mt-1 rounded border border-gray-800 p-1">
                  <div className="font-medium">{c.repo}</div>
                  <div className="text-gray-400">{c.language} • {c.stars} stars</div>
                  <div className="text-gray-500">{c.topics?.join(', ')}</div>
                </div>
              ))}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
