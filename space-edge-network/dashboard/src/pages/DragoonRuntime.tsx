// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getDragoonRuntime, setDragoonRuntime, listDragoonAssets } from '../services/api/dragoon';

export function DragoonRuntimePage() {
  const runtime = useQuery({ queryKey: ['dragoon-runtime'], queryFn: () => getDragoonRuntime() });
  const qc = useQueryClient();
  const setRuntime = useMutation({
    mutationFn: setDragoonRuntime,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['dragoon-runtime'] }),
  });
  const assets = useQuery({ queryKey: ['dragoon-assets'], queryFn: () => listDragoonAssets() });

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Legend of Dragoon Runtime</h1>
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 text-xs text-gray-300">
        <div className="mb-2 text-sm text-gray-400">Runtime target: {runtime.data?.mode || 'loading...'}</div>
        <div className="mb-2 text-sm text-gray-400">Edge chain: {runtime.data?.chain_id || 'none'}</div>
        <button onClick={() => setRuntime.mutateAsync({ mode: 'local' })} className="rounded bg-green-700 px-3 py-1 text-white">Local</button>
        <button onClick={() => setRuntime.mutateAsync({ mode: 'satalight' })} className="rounded bg-blue-700 px-3 py-1 text-white">Satalight</button>
        <div className="mt-4">
          <div className="text-sm text-gray-400">Assets</div>
          {(assets.data || []).map((a: any) => (
            <div key={a.path} className="mt-1 rounded border border-gray-800 p-1">{a.path} — {a.stage_id}</div>
          ))}
          {!assets.data?.length && <div className="text-xs text-gray-500">No assets distributed.</div>}
        </div>
      </div>
    </div>
  );
}
