// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
/**
 * Coordination Server Client for Lia-CLI
 * Connects to the hardened coordination server for multi-agent collaboration
 */

import { WebSocket } from 'ws';
import { createHash, randomBytes } from 'crypto';

export interface CoordinationConfig {
  serverUrl: string;
  agentId: string;
  name: string;
  type: string;
  version: string;
  capabilities: string[];
  secret?: string;
  token?: string;
}

export interface Session {
  id: string;
  owner: string;
  name: string;
  description: string;
  tags: string[];
  visibility: 'private' | 'shared' | 'public';
  participants: string[];
  messageCount: number;
  createdAt: number;
  updatedAt: number;
  metadata: Record<string, unknown>;
}

export interface AgentInfo {
  id: string;
  name: string;
  type: string;
  version: string;
  capabilities: string[];
  status: string;
  connectedAt: number;
  lastHeartbeat: number;
  subscriptions: string[];
}

export type CoordinationEventHandler = (...args: any[]) => void;

export class LiaCoordinationClient {
  private ws: WebSocket | null = null;
  private config: CoordinationConfig;
  private token: string | null = null;
  private connected = false;
  private authenticated = false;
  private messageId = 0;
  private pendingRequests = new Map<number, { resolve: (v: any) => void; reject: (e: Error) => void }>();
  private eventHandlers = new Map<string, Set<CoordinationEventHandler>>();
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 10;
  private reconnectDelay = 2000;
  private heartbeatTimer: NodeJS.Timeout | null = null;
  private requestTimeout = 10000;

  constructor(config: CoordinationConfig) {
    this.config = config;
  }

  /**
   * Exchange the agent secret for a short-lived JWT via the server's
   * POST /api/auth/token. The WebSocket only accepts the JWT (it verifies it
   * with jwt.verify), so a client holding a secret must mint a token first.
   * Derive the HTTP base from the ws(s):// URL.
   */
  private async _fetchToken(): Promise<string> {
    if (this.config.token) return this.config.token;
    if (!this.config.secret) {
      throw new Error('token or secret required for authentication');
    }
    const base = this.config.serverUrl.replace(/^ws/, 'http').replace(/\/ws\/?$/, '');
    const res = await fetch(`${base}/api/auth/token`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ agentId: this.config.agentId, secret: this.config.secret }),
    });
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      throw new Error(`auth token request failed: HTTP ${res.status} ${text.slice(0, 120)}`);
    }
    const data: any = await res.json();
    if (!data?.token) throw new Error('auth token response contained no token');
    this.token = data.token;
    return data.token;
  }

  async connect(): Promise<void> {
    this.token = await this._fetchToken();
    return new Promise((resolve, reject) => {
      this.ws = new WebSocket(this.config.serverUrl);
      
      this.ws.on('open', () => {
        this.connected = true;
        this.reconnectAttempts = 0;
        this._send({ type: 'auth', token: this.token || '' });
      });
      
      this.ws.on('message', (data: Buffer) => this._handleMessage(data.toString()));
      
      this.ws.on('close', () => {
        this.connected = false;
        this.authenticated = false;
        this._clearHeartbeat();
        this._scheduleReconnect();
      });
      
      this.ws.on('error', (err: Error) => {
        this.emit('error', err);
        if (!this.authenticated) reject(err);
      });
      
      const timeout = setTimeout(() => reject(new Error('Connection timeout')), this.requestTimeout);
      
      this.once('auth_result', (result: any) => {
        clearTimeout(timeout);
        if (result.success) {
          this.authenticated = true;
          if (!result.registered) {
            this._send({
              type: 'register',
              agentId: this.config.agentId,
              info: {
                name: this.config.name,
                type: this.config.type,
                version: this.config.version,
                capabilities: this.config.capabilities,
                metadata: {}
              }
            });
          }
          this._startHeartbeat();
          resolve();
        } else {
          reject(new Error(result.reason || 'Authentication failed'));
        }
      });
    });
  }

  private _send(message: any): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
    }
  }

  private _handleMessage(data: string): void {
    try {
      const message = JSON.parse(data);
      
      if (message.id && this.pendingRequests.has(message.id)) {
        const { resolve, reject } = this.pendingRequests.get(message.id)!;
        this.pendingRequests.delete(message.id);
        if (message.success) resolve(message);
        else reject(new Error(message.reason || 'Request failed'));
        return;
      }
      
      this.emit(message.type, message);
    } catch (e) {
      this.emit('error', e);
    }
  }

  private _request(message: any): Promise<any> {
    return new Promise((resolve, reject) => {
      const id = ++this.messageId;
      message.id = id;
      
      const timeout = setTimeout(() => {
        this.pendingRequests.delete(id);
        reject(new Error('Request timeout'));
      }, this.requestTimeout);
      
      this.pendingRequests.set(id, { 
        resolve: (msg) => { clearTimeout(timeout); resolve(msg); }, 
        reject 
      });
      this._send(message);
    });
  }

  private _startHeartbeat(): void {
    this.heartbeatTimer = setInterval(() => {
      if (this.connected && this.ws?.readyState === WebSocket.OPEN) {
        this._send({ type: 'heartbeat' });
      }
    }, 30000);
  }

  private _clearHeartbeat(): void {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = null;
    }
  }

  private _scheduleReconnect(): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      const delay = this.reconnectDelay * Math.pow(1.5, this.reconnectAttempts - 1);
      setTimeout(() => this.connect().catch(() => {}), delay);
    }
  }

  // ─── Session Management ─────────────────────────────────────────

  async createSession(options: { name?: string; description?: string; tags?: string[]; visibility?: 'private' | 'shared' | 'public' } = {}): Promise<Session> {
    const result = await this._request({ type: 'session_create', payload: options });
    return result.session;
  }

  async joinSession(sessionId: string): Promise<boolean> {
    const result = await this._request({ type: 'session_join', payload: { sessionId } });
    return result.success;
  }

  async leaveSession(sessionId: string): Promise<boolean> {
    const result = await this._request({ type: 'session_leave', payload: { sessionId } });
    return result.success;
  }

  async sendSessionMessage(sessionId: string, content: any): Promise<boolean> {
    const result = await this._request({ type: 'session_message', payload: { sessionId, content } });
    return result.success;
  }

  async listSessions(filters?: { visibility?: string; participant?: string }): Promise<{ sessions: Session[] }> {
    return this._request({ type: 'session_list', payload: filters || {} });
  }

  // ─── Direct Messaging ───────────────────────────────────────────

  async sendDirectMessage(targetAgentId: string, payload: any): Promise<boolean> {
    const result = await this._request({ type: 'direct', target: targetAgentId, payload });
    return result.success;
  }

  async broadcast(payload: any): Promise<{ success: boolean; recipients: number }> {
    return this._request({ type: 'broadcast', payload });
  }

  // ─── Subscriptions ──────────────────────────────────────────────

  async subscribe(channel: string): Promise<boolean> {
    const result = await this._request({ type: 'subscribe', payload: { channel } });
    return result.success;
  }

  async unsubscribe(channel: string): Promise<boolean> {
    const result = await this._request({ type: 'unsubscribe', payload: { channel } });
    return result.success;
  }

  // ─── Agent Registry ─────────────────────────────────────────────

  async listAgents(): Promise<{ agents: AgentInfo[] }> {
    return this._request({ type: 'agent_list' });
  }

  // ─── Event System ───────────────────────────────────────────────

  on(event: string, handler: CoordinationEventHandler): void {
    if (!this.eventHandlers.has(event)) {
      this.eventHandlers.set(event, new Set());
    }
    this.eventHandlers.get(event)!.add(handler);
  }

  once(event: string, handler: CoordinationEventHandler): void {
    const onceHandler = (...args: any[]) => {
      handler(...args);
      this.off(event, onceHandler);
    };
    this.on(event, onceHandler);
  }

  off(event: string, handler: CoordinationEventHandler): void {
    this.eventHandlers.get(event)?.delete(handler);
  }

  emit(event: string, ...args: any[]): void {
    this.eventHandlers.get(event)?.forEach(handler => {
      try { handler(...args); } catch (e) { console.error('Event handler error:', e); }
    });
  }

  // ─── Disconnect ─────────────────────────────────────────────────

  disconnect(): void {
    this._clearHeartbeat();
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.connected = false;
    this.authenticated = false;
  }

  // ─── Status ─────────────────────────────────────────────────────

  isConnected(): boolean {
    return this.connected && this.authenticated;
  }

  getAgentId(): string {
    return this.config.agentId;
  }
}

/**
 * Create a coordination client with secure defaults
 */
export function createLiaCoordinationClient(options: {
  serverUrl?: string;
  agentId: string;
  name?: string;
  type?: string;
  version?: string;
  capabilities?: string[];
  secret?: string;
}): LiaCoordinationClient {
  const agentId = options.agentId;
  const serverUrl = options.serverUrl || 'ws://localhost:4126/ws';
  
  return new LiaCoordinationClient({
    serverUrl,
    agentId,
    name: options.name || `Lia-${agentId}`,
    type: options.type || 'lia-cli',
    version: options.version || '1.0.0',
    capabilities: options.capabilities || ['memory', 'chat', 'tasks'],
    secret: options.secret
  });
}