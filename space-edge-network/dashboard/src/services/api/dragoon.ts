// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import axios from "axios";

const BASE = import.meta.env.VITE_SPACE_EDGE_API || "http://localhost:8000";

export const dragoonApi = axios.create({ baseURL: BASE });

export type DragoonRuntime = {
  mode: 'local' | 'satalight';
  chain_id: string | null;
};

export type AssetChunk = {
  path: string;
  stage_id: string;
  offset: number;
  size: number;
  node_hint: number;
};

export type OffloadJob = {
  job_id: string;
  node_id: string;
  priority: number;
};

export const getDragoonRuntime = () => dragoonApi.get<DragoonRuntime>('/v1/dragoon/runtime').then(r => r.data);
export const setDragoonRuntime = (body: DragoonRuntime) => dragoonApi.post('/v1/dragoon/runtime', body).then(r => r.data);
export const listDragoonAssets = () => dragoonApi.get<{ items: AssetChunk[] }>('/v1/dragoon/assets').then(r => r.data.items);
export const addDragoonAsset = (chunk: AssetChunk) => dragoonApi.post('/v1/dragoon/assets', chunk).then(r => r.data);
export const listDragoonJobs = () => dragoonApi.get<{ items: OffloadJob[] }>('/v1/dragoon/offload').then(r => r.data.items);
export const offloadDragoonJob = (job: OffloadJob) => dragoonApi.post('/v1/dragoon/offload', job).then(r => r.data);
