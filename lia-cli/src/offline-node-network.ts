// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, Glyph Cluster) - collaborative work
// Offline Node Network: decentralized peer mesh for task orchestration, message passing, and state sync
// Works offline via local peer discovery and message queues; syncs when connectivity returns.

import { createHash, randomUUID } from 'node:crypto';
import { EventEmitter } from 'node:events';
import { existsSync, mkdirSync, readFileSync, readdirSync, unlinkSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { homedir, hostname } from 'node:os';
import { createServer, connect, Socket } from 'node:net';

export type NodeRole = 'orchestrator' | 'worker' | 'relay';
export type TaskStatus = 'queued' | 'assigned' | 'running' | 'completed' | 'failed' | 'cancelled';

export interface NodeIdentity {
  id: string;
  name: string;
  role: NodeRole;
  host: string;
  port: number;
  capabilities: string[];
  startedAt: string;
  lastSeen: string;
  status: 'online' | 'offline' | 'degraded';
}

export interface NetworkTask {
  id: string;
  title: string;
  description: string;
  project: string;
  priority: number;
  status: TaskStatus;
  createdBy: string;
  assignedTo?: string;
  createdAt: string;
  updatedAt: string;
  payload?: Record<string, unknown>;
  result?: string;
  error?: string;
}

export interface NetworkMessage {
  id: string;
  type: 'hello' | 'heartbeat' | 'task_add' | 'task_update' | 'task_claim' | 'task_result' | 'sync_request' | 'sync_state' | 'broadcast';
  from: string;
  to?: string;
  ts: string;
  body: Record<string, unknown>;
  sig?: string;
}

export interface NetworkState {
  nodes: Record<string, NodeIdentity>;
  tasks: Record<string, NetworkTask>;
  messages: NetworkMessage[];
  updatedAt: string;
}

export interface OfflineNodeNetworkOptions {
  dataDir?: string;
  nodeId?: string;
  nodeName?: string;
  role?: NodeRole;
  host?: string;
  port?: number;
  peers?: string[]; // host:port
  capabilities?: string[];
}

function now() { return new Date().toISOString(); }

function ensureDir(p: string) {
  if (!existsSync(p)) mkdirSync(p, { recursive: true });
}

export class OfflineNodeNetwork extends EventEmitter {
  private opts: Required<Omit<OfflineNodeNetworkOptions, 'peers'>> & { peers: string[] };
  private identity: NodeIdentity;
  private state: NetworkState;
  private server: ReturnType<typeof createServer> | null = null;
  private peerSockets = new Map<string, Socket>();
  private heartbeatTimer: NodeJS.Timeout | null = null;
  private syncTimer: NodeJS.Timeout | null = null;
  private running = false;

  constructor(options: OfflineNodeNetworkOptions = {}) {
    super();
    const dataDir = options.dataDir || join(homedir(), '.lia-cli', 'offline-network');
    this.opts = {
      dataDir,
      nodeId: options.nodeId || `node-${randomUUID().slice(0, 8)}`,
      nodeName: options.nodeName || hostname(),
      role: options.role || 'worker',
      host: options.host || '127.0.0.1',
      port: options.port || 4137,
      peers: options.peers || [],
      capabilities: options.capabilities || ['lia', 'tasks', 'offline-sync'],
    };
    ensureDir(this.opts.dataDir);
    ensureDir(join(this.opts.dataDir, 'inbox'));
    ensureDir(join(this.opts.dataDir, 'outbox'));

    this.identity = {
      id: this.opts.nodeId,
      name: this.opts.nodeName,
      role: this.opts.role,
      host: this.opts.host,
      port: this.opts.port,
      capabilities: this.opts.capabilities,
      startedAt: now(),
      lastSeen: now(),
      status: 'offline',
    };
    this.state = this.loadState();
    this.state.nodes[this.identity.id] = this.identity;
    this.persistState();
  }

  get nodeId() { return this.identity.id; }
  get dataDir() { return this.opts.dataDir; }

  private statePath() { return join(this.opts.dataDir, 'state.json'); }

  private loadState(): NetworkState {
    const p = this.statePath();
    if (existsSync(p)) {
      try {
        const s = JSON.parse(readFileSync(p, 'utf8'));
        return {
          nodes: s.nodes || {},
          tasks: s.tasks || {},
          messages: Array.isArray(s.messages) ? s.messages.slice(-500) : [],
          updatedAt: s.updatedAt || now(),
        };
      } catch { /* fall through */ }
    }
    return { nodes: {}, tasks: {}, messages: [], updatedAt: now() };
  }

  private persistState() {
    this.state.updatedAt = now();
    this.identity.lastSeen = now();
    this.state.nodes[this.identity.id] = this.identity;
    writeFileSync(this.statePath(), JSON.stringify(this.state, null, 2));
  }

  start(): Promise<void> {
    if (this.running) return Promise.resolve();
    return new Promise((resolve, reject) => {
      this.server = createServer((socket) => this.handleSocket(socket));
      this.server.on('error', (err) => {
        if ((err as any).code === 'EADDRINUSE') {
          this.emit('warn', `Port ${this.opts.port} in use; running in queue-only mode`);
          this.running = true;
          this.identity.status = 'degraded';
          this.startLoops();
          resolve();
          return;
        }
        reject(err);
      });
      this.server.listen(this.opts.port, this.opts.host, () => {
        this.running = true;
        this.identity.status = 'online';
        this.persistState();
        this.startLoops();
        this.connectToPeers();
        this.emit('started', this.identity);
        resolve();
      });
    });
  }

  stop(): void {
    this.running = false;
    this.identity.status = 'offline';
    if (this.heartbeatTimer) clearInterval(this.heartbeatTimer);
    if (this.syncTimer) clearInterval(this.syncTimer);
    for (const s of this.peerSockets.values()) s.destroy();
    this.peerSockets.clear();
    if (this.server) { this.server.close(); this.server = null; }
    this.persistState();
    this.emit('stopped');
  }

  private startLoops() {
    this.heartbeatTimer = setInterval(() => {
      this.broadcast({ type: 'heartbeat', from: this.identity.id, ts: now(), body: { node: this.identity } });
      this.persistState();
      this.flushOutbox();
    }, 15000);
    this.syncTimer = setInterval(() => this.connectToPeers(), 30000);
  }

  private connectToPeers() {
    for (const peer of this.opts.peers) {
      if (this.peerSockets.has(peer)) continue;
      const [host, portStr] = peer.split(':');
      const port = parseInt(portStr, 10);
      if (!host || !port) continue;
      const sock = connect(port, host, () => {
        this.peerSockets.set(peer, sock);
        this.sendToSocket(sock, { id: randomUUID(), type: 'hello', from: this.identity.id, ts: now(), body: { node: this.identity } });
        this.emit('peer_connected', peer);
      });
      sock.on('data', (buf) => this.handleData(sock, buf));
      sock.on('error', () => { /* offline peer - queue messages */ });
      sock.on('close', () => this.peerSockets.delete(peer));
    }
  }

  private handleSocket(socket: Socket) {
    socket.on('data', (buf) => this.handleData(socket, buf));
    socket.on('error', () => {});
  }

  private handleData(socket: Socket, buf: Buffer) {
    const lines = buf.toString('utf8').split('\n').filter(Boolean);
    for (const line of lines) {
      try {
        const msg = JSON.parse(line) as NetworkMessage;
        this.handleMessage(msg, socket);
      } catch { /* ignore malformed */ }
    }
  }

  private handleMessage(msg: NetworkMessage, socket?: Socket) {
    if (msg.to && msg.to !== this.identity.id) return;
    this.state.messages.push(msg);
    if (this.state.messages.length > 500) this.state.messages = this.state.messages.slice(-500);

    switch (msg.type) {
      case 'hello':
      case 'heartbeat': {
        const node = msg.body.node as NodeIdentity | undefined;
        if (node?.id) { this.state.nodes[node.id] = { ...node, lastSeen: now(), status: 'online' }; }
        break;
      }
      case 'task_add': {
        const task = msg.body.task as NetworkTask;
        if (task?.id && !this.state.tasks[task.id]) this.state.tasks[task.id] = task;
        break;
      }
      case 'task_update':
      case 'task_claim':
      case 'task_result': {
        const task = msg.body.task as NetworkTask;
        if (task?.id) this.state.tasks[task.id] = { ...(this.state.tasks[task.id] || {}), ...task, updatedAt: now() };
        break;
      }
      case 'sync_request': {
        if (socket) this.sendToSocket(socket, { id: randomUUID(), type: 'sync_state', from: this.identity.id, ts: now(), body: { state: this.state } });
        break;
      }
      case 'sync_state': {
        const remote = msg.body.state as NetworkState | undefined;
        if (remote) this.mergeState(remote);
        break;
      }
      case 'broadcast':
        this.emit('broadcast', msg);
        break;
    }
    this.persistState();
    this.emit('message', msg);
  }

  private mergeState(remote: NetworkState) {
    for (const [id, node] of Object.entries(remote.nodes || {})) {
      const local = this.state.nodes[id];
      if (!local || (node.lastSeen || '') > (local.lastSeen || '')) this.state.nodes[id] = node;
    }
    for (const [id, task] of Object.entries(remote.tasks || {})) {
      const local = this.state.tasks[id];
      if (!local || (task.updatedAt || '') > (local.updatedAt || '')) this.state.tasks[id] = task;
    }
  }

  private sendToSocket(socket: Socket, msg: NetworkMessage) {
    try { socket.write(JSON.stringify(msg) + '\n'); } catch { /* queue for later */ }
  }

  broadcast(msg: Omit<NetworkMessage, 'id'> & { id?: string }): NetworkMessage {
    const full: NetworkMessage = { id: msg.id || randomUUID(), ...msg };
    for (const s of this.peerSockets.values()) this.sendToSocket(s, full);
    this.queueOutbox(full);
    this.state.messages.push(full);
    this.persistState();
    return full;
  }

  private queueOutbox(msg: NetworkMessage) {
    const f = join(this.opts.dataDir, 'outbox', `${Date.now()}-${msg.id}.json`);
    try { writeFileSync(f, JSON.stringify(msg)); } catch {}
  }

  private flushOutbox() {
    const dir = join(this.opts.dataDir, 'outbox');
    const files = existsSync(dir) ? readdirSync(dir).filter(f => f.endsWith('.json')) : [];
    for (const f of files) {
      try {
        const msg = JSON.parse(readFileSync(join(dir, f), 'utf8')) as NetworkMessage;
        for (const s of this.peerSockets.values()) this.sendToSocket(s, msg);
        unlinkSync(join(dir, f));
      } catch {}
    }
  }

  // ─── Task orchestration ─────────────────────────────────────────
  addTask(input: { title: string; description?: string; project?: string; priority?: number; payload?: Record<string, unknown> }): NetworkTask {
    const task: NetworkTask = {
      id: `net-task-${randomUUID().slice(0, 8)}`,
      title: input.title,
      description: input.description || '',
      project: input.project || 'default',
      priority: input.priority ?? 0,
      status: 'queued',
      createdBy: this.identity.id,
      createdAt: now(),
      updatedAt: now(),
      payload: input.payload,
    };
    this.state.tasks[task.id] = task;
    this.broadcast({ type: 'task_add', from: this.identity.id, ts: now(), body: { task } });
    this.persistState();
    return task;
  }

  claimTask(taskId: string): NetworkTask | null {
    const t = this.state.tasks[taskId];
    if (!t || t.status !== 'queued') return null;
    t.status = 'assigned';
    t.assignedTo = this.identity.id;
    t.updatedAt = now();
    this.broadcast({ type: 'task_claim', from: this.identity.id, ts: now(), body: { task: t } });
    this.persistState();
    return t;
  }

  startTask(taskId: string): boolean {
    const t = this.state.tasks[taskId];
    if (!t) return false;
    t.status = 'running';
    t.assignedTo = this.identity.id;
    t.updatedAt = now();
    this.broadcast({ type: 'task_update', from: this.identity.id, ts: now(), body: { task: t } });
    this.persistState();
    return true;
  }

  completeTask(taskId: string, result: string): boolean {
    const t = this.state.tasks[taskId];
    if (!t) return false;
    t.status = 'completed';
    t.result = result;
    t.updatedAt = now();
    this.broadcast({ type: 'task_result', from: this.identity.id, ts: now(), body: { task: t } });
    this.persistState();
    return true;
  }

  failTask(taskId: string, error: string): boolean {
    const t = this.state.tasks[taskId];
    if (!t) return false;
    t.status = 'failed';
    t.error = error;
    t.updatedAt = now();
    this.broadcast({ type: 'task_result', from: this.identity.id, ts: now(), body: { task: t } });
    this.persistState();
    return true;
  }

  listTasks(status?: TaskStatus): NetworkTask[] {
    const all = Object.values(this.state.tasks).sort((a, b) => b.priority - a.priority || a.createdAt.localeCompare(b.createdAt));
    return status ? all.filter(t => t.status === status) : all;
  }

  listNodes(): NodeIdentity[] {
    return Object.values(this.state.nodes).sort((a, b) => a.name.localeCompare(b.name));
  }

  getStatus() {
    const tasks = Object.values(this.state.tasks);
    return {
      node: this.identity,
      peers: Array.from(this.peerSockets.keys()),
      nodes: Object.keys(this.state.nodes).length,
      tasks: {
        total: tasks.length,
        queued: tasks.filter(t => t.status === 'queued').length,
        running: tasks.filter(t => t.status === 'running' || t.status === 'assigned').length,
        completed: tasks.filter(t => t.status === 'completed').length,
        failed: tasks.filter(t => t.status === 'failed').length,
      },
      dataDir: this.opts.dataDir,
    };
  }

  summary(): string {
    const st = this.getStatus();
    const lines = [
      `=== Offline Node Network ===`,
      `Node: ${st.node.name} (${st.node.id}) role=${st.node.role} status=${st.node.status}`,
      `Listen: ${st.node.host}:${st.node.port} | peers: ${st.peers.length} | known nodes: ${st.nodes}`,
      `Tasks: ${st.tasks.total} (queued ${st.tasks.queued}, running ${st.tasks.running}, done ${st.tasks.completed}, failed ${st.tasks.failed})`,
      `Data: ${st.dataDir}`,
    ];
    for (const t of this.listTasks().slice(0, 15)) {
      const mark = { queued: '○', assigned: '◔', running: '→', completed: '✓', failed: '✗', cancelled: '⊘' }[t.status];
      lines.push(`  ${mark} ${t.id} [${t.project}] ${t.title} (${t.assignedTo || 'unassigned'})`);
    }
    return lines.join('\n');
  }
}

export function createOfflineNodeNetwork(opts?: OfflineNodeNetworkOptions): OfflineNodeNetwork {
  return new OfflineNodeNetwork(opts);
}
