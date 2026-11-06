// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { offloadDragoonJob, listDragoonJobs } from '../services/api/dragoon';

export function DragoonOffloadPage() {
  const jobs = useQuery({ queryKey: ['dragoon-offload'], queryFn: () => listDragoonJobs() });
  const qc = useQueryClient();
  const offload = useMutation({ mutationFn: (job: { job_id: string; node_id: string; priority?: number }) => offloadDragoonJob(job), onSuccess: () => qc.invalidateQueries({ queryKey: ['dragoon-offload'] }) });

  return (
    <div className="space-y-4">
      <h1 className="text-lg font-semibold">Dragoon Offload</h1>
      <div className="rounded-lg border border-gray-800 bg-gray-900 p-4 text-xs text-gray-300">
        <div className="mb-2 text-sm text-gray-400">Satalight compute jobs</div>
        <div className="mb-2 flex flex-col gap-2 md:flex-row">
          <input id="jobId" placeholder="job_id" className="rounded border border-gray-700 bg-gray-800 p-1 text-xs text-white" />
          <input id="nodeId" placeholder="node_id" className="rounded border border-gray-700 bg-gray-800 p-1 text-xs text-white" />
          <button onClick={() => {
            const job_id = (document.getElementById('jobId') as HTMLInputElement).value || 'job-' + Date.now();
            const node_id = (document.getElementById('nodeId') as HTMLInputElement).value || 'local';
            offload.mutateAsync({ job_id, node_id });
          }} className="rounded bg-blue-700 px-3 py-1 text-white">Offload</button>
        </div>
        {(jobs.data || []).map((j: any) => (
          <div key={j.job_id} className="mt-1 rounded border border-gray-800 p-1">{j.job_id} -> {j.node_id} [priority {j.priority}]</div>
        ))}
        {!jobs.data?.length && <div className="text-xs text-gray-500">No offload jobs.</div>}
      </div>
    </div>
  );
}
