// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { listSatellites, listDrones, listMissions, getEdgeStatus, connectEdge, disconnectEdge } from '../../services/api/space-edge';

function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="rounded-lg border border-gray-800 bg-gray-900 p-4">
      <h3 className="mb-2 text-sm font-semibold text-gray-300">{title}</h3>
      {children}
    </div>
  );
}

function StatusBadge({ status }: { status: string }) {
  const color =
    status === 'active' || status === 'connected'
      ? 'text-green-400'
      : status === 'failed' || status === 'decommissioned'
      ? 'text-red-400'
      : 'text-yellow-400';
  return <span className={color}>{status}</span>;
}

export function SatelliteGrid() {
  const satellites = useQuery({ queryKey: ['satellites'], queryFn: () => listSatellites() });
  const drones = useQuery({ queryKey: ['drones'], queryFn: () => listDrones() });
  const missions = useQuery({ queryKey: ['missions'], queryFn: () => listMissions() });
  const edge = useQuery({ queryKey: ['edge'], queryFn: getEdgeStatus });
  const qc = useQueryClient();

  const connect = useMutation({
    mutationFn: connectEdge,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['edge'] }),
  });
  const disconnect = useMutation({
    mutationFn: disconnectEdge,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['edge'] }),
  });

  const status = (edge.data?.status || 'unknown') as string;

  return (
    <div className="space-y-4">
      <Card title="Earthnet Edge">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-xs text-gray-400">Status: <StatusBadge status={status} /></div>
            <div className="text-xs text-gray-400">Uplink: {edge.data?.uplink || 'none'}</div>
            <div className="text-xs text-gray-400">Chain: {edge.data?.chain_id || 'none'}</div>
          </div>
          <div className="space-x-2">
            <button onClick={() => connect.mutateAsync()} className="rounded bg-green-700 px-3 py-1 text-xs text-white">Connect</button>
            <button onClick={() => disconnect.mutateAsync()} className="rounded bg-red-700 px-3 py-1 text-xs text-white">Disconnect</button>
          </div>
        </div>
      </Card>

      <Card title="Satellites">
        <div className="grid grid-cols-1 gap-2 md:grid-cols-2">
          {(satellites.data || []).map((sat) => (
            <div key={sat.id} className="rounded border border-gray-800 p-2 text-xs">
              <div className="font-medium">{sat.name}</div>
              <div>Status: <StatusBadge status={sat.status} /></div>
              <div>Alt: {sat.altitude_km} km | Inc: {sat.inclination_deg}°</div>
              <div>Chain: {sat.chain_id || '—'}</div>
            </div>
          ))}
          {!satellites.data?.length && <div className="text-xs text-gray-500">No satellites registered.</div>}
        </div>
      </Card>

      <Card title="Drones">
        <div className="grid grid-cols-1 gap-2 md:grid-cols-2">
          {(drones.data || []).map((d) => (
            <div key={d.id} className="rounded border border-gray-800 p-2 text-xs">
              <div className="font-medium">{d.name}</div>
              <div>Type: {d.type}</div>
              <div>Status: <StatusBadge status={d.status} /></div>
              <div>Range: {d.range_km} km | Payload: {d.payload_kg} kg</div>
            </div>
          ))}
          {!drones.data?.length && <div className="text-xs text-gray-500">No drones registered.</div>}
        </div>
      </Card>

      <Card title="Missions">
        <div className="space-y-2 text-xs">
          {(missions.data || []).map((m) => (
            <div key={m.id} className="flex items-center justify-between rounded border border-gray-800 p-2">
              <div>
                <div className="font-medium">{m.type.toUpperCase()} {m.id}</div>
                <div className="text-gray-400">Drone: {m.drone_id} | Satellite: {m.satellite_id || '—'}</div>
              </div>
              <StatusBadge status={m.status} />
            </div>
          ))}
          {!missions.data?.length && <div className="text-xs text-gray-500">No missions planned.</div>}
        </div>
      </Card>
    </div>
  );
}
