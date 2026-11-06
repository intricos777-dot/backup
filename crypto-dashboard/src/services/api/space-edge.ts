// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import axios from "axios";

const BASE = import.meta.env.VITE_SPACE_EDGE_API || "http://localhost:8000";

export const spaceEdgeApi = axios.create({ baseURL: BASE });

export type Satellite = {
  id: string;
  name: string;
  status: "defunct" | "reactivated" | "active" | "decommissioned";
  orbit_type: string;
  inclination_deg: number;
  altitude_km: number;
  chain_id: string | null;
  last_seen: string | null;
  health: Record<string, string>;
};

export type Drone = {
  id: string;
  name: string;
  type: "servicing" | "inspection" | "transport";
  status: "docked" | "airborne" | "mission" | "maintenance";
  home_station: string;
  range_km: number;
  payload_kg: number;
  current_lat: number | null;
  current_lon: number | null;
};

export type Mission = {
  id: string;
  drone_id: string;
  satellite_id: string | null;
  type: "repair" | "inspect" | "relay" | "ferry";
  priority: number;
  status: "planned" | "active" | "completed" | "failed";
  assigned_station: string | null;
  eta: string | null;
  notes: string;
};

export type EdgeStatus = {
  status: "disconnected" | "connecting" | "connected" | "failed";
  uplink: string | null;
  chain_id: string | null;
  last_error: string | null;
};

export const listSatellites = (chain_id?: string, status?: string) =>
  spaceEdgeApi.get<{ items: Satellite[] }>("/v1/satellites", { params: { chain_id, status } }).then(r => r.data.items);

export const listDrones = (status?: string) =>
  spaceEdgeApi.get<{ items: Drone[] }>("/v1/drones", { params: { status } }).then(r => r.data.items);

export const listMissions = (drone_id?: string) =>
  spaceEdgeApi.get<{ items: Mission[] }>("/v1/missions", { params: { drone_id } }).then(r => r.data.items);

export const getEdgeStatus = () =>
  spaceEdgeApi.get<EdgeStatus>("/v1/edge").then(r => r.data);

export const connectEdge = () =>
  spaceEdgeApi.post("/v1/edge/connect").then(r => r.data);

export const disconnectEdge = () =>
  spaceEdgeApi.post("/v1/edge/disconnect").then(r => r.data);
