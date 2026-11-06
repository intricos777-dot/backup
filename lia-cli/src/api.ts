// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { Config } from "./config.js";

export interface StatusResponse {
  status: string;
  exchange: string;
  balances: any[];
  coinbaseConfigured: boolean;
  timestamp: string;
}

export interface SkillPayload {
  name: string;
  description: string;
  content: string;
  source: string;
}

export interface AgentMessage {
  role: "user" | "lia" | "system";
  content: string;
  source: string;
}

export class BridgeAPI {
  private base: string;

  constructor(config: Config) {
    this.base = config.apiBase;
  }

  async status(): Promise<StatusResponse> {
    const res = await fetch(`${this.base}/status`);
    return res.json() as Promise<StatusResponse>;
  }

  async logMessage(msg: AgentMessage): Promise<void> {
    try {
      await fetch(`${this.base}/agent-message`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(msg),
      });
    } catch {
      // silently fail – bridge may be offline
    }
  }

  async saveSkill(payload: SkillPayload): Promise<string> {
    const res = await fetch(`${this.base}/skill`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const text = await res.text();
      throw new Error(`Failed to save skill: ${res.status} ${text}`);
    }
    const data = await res.json();
    return (data as { skill: string }).skill;
  }

  async listSkills(): Promise<{ name: string; exists: boolean }[]> {
    try {
      const res = await fetch(`${this.base}/skills`);
      if (!res.ok) return [];
      const data = await res.json();
      return (data as { skills: any[] }).skills || [];
    } catch {
      return [];
    }
  }

  async isReachable(): Promise<boolean> {
    try {
      const res = await fetch(`${this.base}/status`, { signal: AbortSignal.timeout(2000) });
      return true;
    } catch {
      return false;
    }
  }
}
