// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
/**
 * Coordination Server Client for Lia-Groq-Bridge (Plain JavaScript)
 * Connects to the hardened coordination server for multi-agent collaboration
 */

import { WebSocket } from 'ws';
import { EventEmitter } from 'events';

export class LiaGroqCoordinationClient extends EventEmitter {
  constructor(config) {
    super();
    this.config = config;
    this.ws = null;
    this.token = null;
    this.connected = false;
    this.authenticated = false;
    this.messageId = 0;
    this.pendingRequests = new Map();
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 10;
    this.reconnectDelay = 2000;
    this.heartbeatTimer = null;
    this.requestTimeout = 10000;
    // Derive REST URL from WebSocket URL
    this.restUrl = config.serverUrl
      .replace('ws://', 'http://')
      .replace('wss://', 'https://')
      .replace('/ws', '');
  }

  async _getToken(agentId, secret) {
    const res = await fetch(`${this.restUrl}/api/auth/token`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ agentId, secret })
    });
    if (!res.ok) throw new Error('Failed to get token');
    const data = await res.json();
    return data.token;
  }

  async connect() {
    // Fetch token using secret from config if not already set
    if (!this.token && this.config.secret) {
      this.token = await this._getToken(this.config.agentId, this.config.secret);
    }
    
    return new Promise((resolve, reject) => {
      this.ws = new WebSocket(this.config.serverUrl);
      
      this.ws.on('open', () => {
        this.connected = true;
        this.reconnectAttempts = 0;
        this._send({ type: 'auth', token: this.token || '' });
      });
      
      this.ws.on('message', (data) => this._handleMessage(data.toString()));
      
      this.ws.on('close', () => {
        this.connected = false;
        this.authenticated = false;
        this._clearHeartbeat();
        this.emit('disconnect');
        this._scheduleReconnect();
      });
      
      this.ws.on('error', (err) => {
        this.emit('error', err);
        if (!this.authenticated) reject(err);
      });
      
      const timeout = setTimeout(() => reject(new Error('Connection timeout')), this.requestTimeout);
      
      this.once('auth_result', (result) => {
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

  _send(message) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
    }
  }

  _handleMessage(data) {
    try {
      const message = JSON.parse(data);
      
      if (message.id && this.pendingRequests.has(message.id)) {
        const { resolve, reject } = this.pendingRequests.get(message.id);
        this.pendingRequests.delete(message.id);
        if (message.success) resolve(message);
        else reject(new Error(message.reason || 'Request failed'));
        return;
      }
      
      // Don't emit 'error' type as event to avoid unhandled error crashes
      if (message.type !== 'error') {
        this.emit(message.type, message);
      } else {
        console.log('[coord] Server message:', message);
      }
    } catch (e) {
      this.emit('error', e);
    }
  }

  _request(message) {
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

  _startHeartbeat() {
    this.heartbeatTimer = setInterval(() => {
      if (this.connected && this.ws?.readyState === WebSocket.OPEN) {
        this._send({ type: 'heartbeat' });
      }
    }, 30000);
  }

  _clearHeartbeat() {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = null;
    }
  }

  _scheduleReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      const delay = this.reconnectDelay * Math.pow(1.5, this.reconnectAttempts - 1);
      setTimeout(() => this.connect().catch(() => {}), delay);
    }
  }

  // ─── Session Management ─────────────────────────────────────────

  async createSession(options = {}) {
    const result = await this._request({ type: 'session_create', payload: options });
    return result.session;
  }

  async joinSession(sessionId) {
    const result = await this._request({ type: 'session_join', payload: { sessionId } });
    return result.success;
  }

  async leaveSession(sessionId) {
    const result = await this._request({ type: 'session_leave', payload: { sessionId } });
    return result.success;
  }

  async sendSessionMessage(sessionId, content) {
    const result = await this._request({ type: 'session_message', payload: { sessionId, content } });
    return result.success;
  }

  async listSessions(filters = {}) {
    return this._request({ type: 'session_list', payload: filters });
  }

  // ─── Direct Messaging ───────────────────────────────────────────

  async sendDirectMessage(targetAgentId, payload) {
    const result = await this._request({ type: 'direct', target: targetAgentId, payload });
    return result.success;
  }

  async broadcast(payload) {
    return this._request({ type: 'broadcast', payload });
  }

  // ─── Subscriptions ──────────────────────────────────────────────

  async subscribe(channel) {
    const result = await this._request({ type: 'subscribe', payload: { channel } });
    return result.success;
  }

  async unsubscribe(channel) {
    const result = await this._request({ type: 'unsubscribe', payload: { channel } });
    return result.success;
  }

  // ─── Agent Registry ─────────────────────────────────────────────

  async listAgents() {
    return this._request({ type: 'agent_list' });
  }

  // ─── Status ─────────────────────────────────────────────────────

  isConnected() {
    return this.connected && this.authenticated;
  }

  getAgentId() {
    return this.config.agentId;
  }

  // ─── Disconnect ─────────────────────────────────────────────────

  disconnect() {
    this._clearHeartbeat();
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.connected = false;
    this.authenticated = false;
  }
}

/**
 * Create a coordination client with secure defaults
 */
export function createLiaGroqCoordinationClient(options) {
  const agentId = options.agentId;
  const serverUrl = options.serverUrl || 'ws://localhost:4126/ws';
  
  return new LiaGroqCoordinationClient({
    serverUrl,
    agentId,
    name: options.name || `LiaGroq-${agentId}`,
    type: options.type || 'lia-groq-bridge',
    version: options.version || '1.0.0',
    capabilities: options.capabilities || ['trading', 'chat', 'api', 'websocket', 'market-data'],
    secret: options.secret
  });
}