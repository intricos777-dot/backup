// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import axios from "axios";

const BASE = import.meta.env.VITE_SPACE_EDGE_API || "http://localhost:8000";

export const spaceEdgeApi = axios.create({ baseURL: BASE });

export const listSatellites = (chain_id?: string, status?: string) =>
  spaceEdgeApi.get<{ items: any[] }>("/v1/satellites", { params: { chain_id, status } }).then(r => r.data.items);

export const listDrones = (status?: string) =>
  spaceEdgeApi.get<{ items: any[] }>("/v1/drones", { params: { status } }).then(r => r.data.items);

export const listMissions = (drone_id?: string) =>
  spaceEdgeApi.get<{ items: any[] }>("/v1/missions", { params: { drone_id } }).then(r => r.data.items);

export const getEdgeStatus = () =>
  spaceEdgeApi.get("/v1/edge").then(r => r.data);

export const connectEdge = () =>
  spaceEdgeApi.post("/v1/edge/connect").then(r => r.data);

export const disconnectEdge = () =>
  spaceEdgeApi.post("/v1/edge/disconnect").then(r => r.data);

export const listMiners = () =>
  spaceEdgeApi.get<{ items: any[] }>("/v1/mining").then(r => r.data.items);

export const linScan = (paths: string[]) =>
  spaceEdgeApi.post("/v1/security/lin/scan", paths).then(r => r.data);

export const listCerebellumNodes = () =>
  spaceEdgeApi.get<{ items: any[] }>("/v1/cerebellum").then(r => r.data.items);

export const registerCerebellumNode = (node: any) =>
  spaceEdgeApi.post("/v1/cerebellum", node).then(r => r.data);

export const listPatrols = () =>
  spaceEdgeApi.get<{ items: any[] }>("/v1/patrols").then(r => r.data.items);

export const runPatrol = (queries: string[]) =>
  spaceEdgeApi.post<{ items: any[] }>("/v1/patrols", queries.map(q => ({ query: q, min_stars: 50 }))).then(r => r.data);

export const listQuantumNodes = () =>
  spaceEdgeApi.get<{ items: any[] }>("/v1/quantum-loop").then(r => r.data.items);

export const attachQuantumNode = (nodeId: string) =>
  spaceEdgeApi.post(`/v1/quantum-loop/${encodeURIComponent(nodeId)}/attach`).then(r => r.data);

export const detachQuantumNode = (nodeId: string) =>
  spaceEdgeApi.post(`/v1/quantum-loop/${encodeURIComponent(nodeId)}/detach`).then(r => r.data);
