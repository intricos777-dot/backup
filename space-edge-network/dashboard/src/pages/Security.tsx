// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { linScan } from '../services/api/space-edge';

export function SecurityPage() {
  const scans = useQuery({ queryKey: ['security'], queryFn: () => ({ health: { lin_enabled: true, bde_enabled: true } }) });
  const qc = useQueryClient();
  const scan = useMutation({
    mutationFn: () => linScan(['/home/livings/Projects']),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['security'] }),
  });

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Security Grid</h1>
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 text-xs text-gray-300">
        <div className="mb-2">LIN: {scans.data?.health?.lin_enabled ? 'enabled' : 'disabled'}</div>
        <div className="mb-2">BDE biometrics: {scans.data?.health?.bde_enabled ? 'enabled' : 'disabled'}</div>
        <button onClick={() => scan.mutateAsync()} className="rounded bg-blue-700 px-3 py-1 text-white">Run LIN scan</button>
        {scan.data && (
          <div className="mt-2">
            <div className="text-gray-400">Scanned: {scan.data.scanned_paths} paths</div>
            <div className="text-gray-400">Findings: {scan.data.findings.length}</div>
            {scan.data.findings.map((f, i) => (
              <div key={i} className="mt-1 rounded border border-gray-800 p-1">{f.severity}: {f.path} — {f.detail}</div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
