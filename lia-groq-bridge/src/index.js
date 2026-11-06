// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import express from 'express';
import { createServer } from 'http';
import { WebSocketServer } from 'ws';
import { v4 as uuidv4 } from 'uuid';
import { config } from 'dotenv';
import { appendFileSync, existsSync, mkdirSync, readFileSync } from 'fs';
import { join, resolve } from 'path';
import { createHash, randomBytes, timingSafeEqual } from 'crypto';
import rateLimit from 'express-rate-limit';
import helmet from 'helmet';
import cors from 'cors';
import { createLiaGroqCoordinationClient } from './coordination-client.js';

config();

// Coordination server integration
let coordinationClient = null;
const COORD_SERVER_URL = process.env.COORD_SERVER_URL || 'ws://localhost:4126/ws';
const COORD_SECRET = process.env.COORD_SECRET || '';
const COORD_AGENT_ID = `lia-groq-${process.pid}-${Date.now().toString(36)}`;

const PORT = Number(process.env.PORT || 4125);
const LIA_API = process.env.LIA_API_URL || 'http://localhost:4123';
const LOG_DIR = process.env.LOG_DIR || './data';
const ADMIN_TOKEN = process.env.ADMIN_TOKEN || '';
const ALLOWED_ORIGINS = (process.env.ALLOWED_ORIGINS || 'http://localhost:3000,http://localhost:4125,http://127.0.0.1:3000,http://127.0.0.1:4125').split(',');
const TLS_CERT = process.env.TLS_CERT_PATH || '';
const TLS_KEY = process.env.TLS_KEY_PATH || '';
const MAX_BODY_SIZE = '100kb';
const RATE_LIMIT_WINDOW = 60000; // 1 minute
const RATE_LIMIT_MAX = 60; // requests per window
const WS_RATE_LIMIT = 20; // messages per minute per connection

function ensureDir(dir) {
  const safeDir = resolve(dir);
  const baseDir = resolve(LOG_DIR);
  if (!safeDir.startsWith(baseDir)) {
    throw new Error('Invalid log directory');
  }
  if (!existsSync(safeDir)) mkdirSync(safeDir, { recursive: true, mode: 0o700 });
}

function log(type, data) {
  ensureDir(LOG_DIR);
  const entry = JSON.stringify({ type, data, timestamp: new Date().toISOString() }) + '\n';
  appendFileSync(join(LOG_DIR, 'bridge.log'), entry, { mode: 0o600 });
}

function verifyAdminToken(token) {
  if (!ADMIN_TOKEN) return false;
  const provided = Buffer.from(token || '', 'utf8');
  const expected = Buffer.from(ADMIN_TOKEN, 'utf8');
  if (provided.length !== expected.length) return false;
  return timingSafeEqual(provided, expected);
}

function sanitizeInput(input, maxLength = 1000) {
  if (typeof input !== 'string') return '';
  return input.slice(0, maxLength).replace(/[\0\n\r]/g, '');
}

function validateMessageArray(messages, maxMessages = 50, maxContentLength = 4000) {
  if (!Array.isArray(messages)) return false;
  if (messages.length > maxMessages) return false;
  for (const msg of messages) {
    if (!msg || typeof msg !== 'object') return false;
    if (!['system', 'user', 'assistant'].includes(msg.role)) return false;
    if (typeof msg.content !== 'string' || msg.content.length > maxContentLength) return false;
  }
  return true;
}

// ── Express App Setup ───────────────────────────────────────────

const app = express();

// Security middleware
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'"],
      styleSrc: ["'self'"],
      connectSrc: ["'self'", "ws:", "wss:"],
    }
  },
  crossOriginEmbedderPolicy: false,
  hsts: { maxAge: 31536000, includeSubDomains: true }
}));

app.use(cors({
  origin: (origin, callback) => {
    if (!origin || ALLOWED_ORIGINS.includes(origin)) {
      callback(null, true);
    } else {
      callback(new Error('Not allowed by CORS'));
    }
  },
  credentials: true,
  methods: ['GET', 'POST', 'DELETE'],
  allowedHeaders: ['Content-Type', 'Authorization']
}));

app.use(express.json({ limit: MAX_BODY_SIZE }));
app.use(express.urlencoded({ extended: true, limit: MAX_BODY_SIZE }));

// Rate limiting
const apiLimiter = rateLimit({
  windowMs: RATE_LIMIT_WINDOW,
  max: RATE_LIMIT_MAX,
  message: { error: { message: 'Too many requests', type: 'rate_limit_error' } },
  standardHeaders: true,
  legacyHeaders: false,
  keyGenerator: (req) => req.ip
});
app.use('/v1/', apiLimiter);

const authLimiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 5,
  message: { error: { message: 'Too many authentication attempts', type: 'rate_limit_error' } }
});

const server = createServer(app);

// ── WebSocket with Origin Check ────────────────────────────────

const wss = new WebSocketServer({ 
  server, 
  path: '/ws',
  verifyClient: (info, callback) => {
    const origin = info.origin;
    if (!origin || ALLOWED_ORIGINS.includes(origin)) {
      callback(true);
    } else {
      callback(false, 403, 'Origin not allowed');
    }
  }
});

// Per-connection rate limiting
const wsRateLimits = new Map();
function checkWsRateLimit(ws) {
  const ip = ws._socket.remoteAddress || 'unknown';
  const now = Date.now();
  const windowStart = Math.floor(now / RATE_LIMIT_WINDOW) * RATE_LIMIT_WINDOW;
  const key = `${ip}:${windowStart}`;
  
  const count = (wsRateLimits.get(key) || 0) + 1;
  wsRateLimits.set(key, count);
  
  // Cleanup
  if (wsRateLimits.size > 500) {
    const cutoff = now - RATE_LIMIT_WINDOW * 2;
    for (const [k, v] of wsRateLimits.entries()) {
      const wsStart = parseInt(k.split(':')[1], 10);
      if (wsStart < cutoff) wsRateLimits.delete(k);
    }
  }
  
  return count <= WS_RATE_LIMIT;
}

// ── In-Memory Stores (with TTL cleanup) ────────────────────────

const conversations = new Map();
const CONVERSATION_TTL = 24 * 60 * 60 * 1000; // 24 hours
const MAX_CONVERSATIONS = 1000;

function cleanupConversations() {
  const now = Date.now();
  for (const [id, conv] of conversations.entries()) {
    if (now - conv.lastAccess > CONVERSATION_TTL) {
      conversations.delete(id);
    }
  }
  if (conversations.size > MAX_CONVERSATIONS) {
    // Remove oldest
    const sorted = Array.from(conversations.entries()).sort((a, b) => a[1].lastAccess - b[1].lastAccess);
    const toRemove = sorted.slice(0, conversations.size - MAX_CONVERSATIONS);
    for (const [id] of toRemove) conversations.delete(id);
  }
}
setInterval(cleanupConversations, 60 * 60 * 1000); // hourly

// ── Health & Models ────────────────────────────────────────────

app.get('/health', (_req, res) => res.json({ status: 'ok', lia_api: LIA_API }));

// Coordination status endpoint
app.get('/coord/status', (_req, res) => {
  res.json({
    connected: coordinationClient?.isConnected() || false,
    agentId: coordinationClient?.getAgentId() || null,
    serverUrl: COORD_SERVER_URL
  });
});

app.get('/v1/models', (_req, res) => {
  res.json({
    object: 'list',
    data: [
      { id: 'lia-bridge', object: 'model', created: Math.floor(Date.now() / 1000), owned_by: 'lia' },
      { id: 'lia-trading', object: 'model', created: Math.floor(Date.now() / 1000), owned_by: 'lia' },
    ],
  });
});

// ── Admin Endpoints (Protected) ────────────────────────────────

app.get('/admin/stats', (req, res) => {
  const token = req.headers['x-admin-token'] || req.query.token;
  if (!verifyAdminToken(token)) {
    return res.status(401).json({ error: { message: 'Unauthorized', type: 'auth_error' } });
  }
  res.json({
    conversations: conversations.size,
    uptime: process.uptime(),
    memory: process.memoryUsage(),
    rateLimitEntries: wsRateLimits.size
  });
});

app.post('/admin/cleanup', (req, res) => {
  const token = req.headers['x-admin-token'] || req.body.token;
  if (!verifyAdminToken(token)) {
    return res.status(401).json({ error: { message: 'Unauthorized', type: 'auth_error' } });
  }
  cleanupConversations();
  res.json({ cleaned: true });
});

// ── OpenAI-compatible Chat Completions ─────────────────────────

app.post('/v1/chat/completions', async (req, res) => {
  try {
    const { model, messages, stream, conversation_id, temperature, max_tokens } = req.body;

    if (!validateMessageArray(messages)) {
      return res.status(400).json({ 
        error: { message: 'Invalid messages array', type: 'invalid_request_error' } 
      });
    }

    const convId = sanitizeInput(conversation_id || uuidv4(), 64);
    if (!conversations.has(convId)) {
      if (conversations.size >= MAX_CONVERSATIONS) {
        cleanupConversations();
      }
      conversations.set(convId, { messages: [], lastAccess: Date.now() });
    }
    const conv = conversations.get(convId);
    conv.lastAccess = Date.now();
    conv.messages.push(...messages);

    const lastMsg = messages[messages.length - 1]?.content || '';
    const systemMsg = messages.find((m) => m.role === 'system')?.content || 
      'You are Lia, an AI trading assistant integrated with the crypto bot system.';

    if (stream) {
      res.writeHead(200, {
        'Content-Type': 'text/event-stream',
        'Cache-Control': 'no-cache',
        Connection: 'keep-alive',
        'X-Accel-Buffering': 'no'
      });

      const liaisonResponse = await callLiaAPI(systemMsg, lastMsg, conv.messages);

      // Stream in chunks
      const chunks = liaisonResponse.match(/.{1,80}/g) || [liaisonResponse];
      for (const chunk of chunks) {
        const payload = {
          id: `chatcmpl-${uuidv4()}`,
          object: 'chat.completion.chunk',
          created: Math.floor(Date.now() / 1000),
          model: model || 'lia-bridge',
          choices: [{ delta: { content: chunk }, index: 0, finish_reason: null }],
        };
        res.write(`data: ${JSON.stringify(payload)}\n\n`);
        await new Promise(r => setTimeout(r, 10));
      }

      const finish = {
        id: `chatcmpl-${uuidv4()}`,
        object: 'chat.completion.chunk',
        created: Math.floor(Date.now() / 1000),
        model: model || 'lia-bridge',
        choices: [{ delta: {}, index: 0, finish_reason: 'stop' }],
      };
      res.write(`data: ${JSON.stringify(finish)}\n\n`);
      res.write('data: [DONE]\n\n');
      res.end();
      return;
    }

    const liaisonResponse = await callLiaAPI(systemMsg, lastMsg, conv.messages);
    conv.messages.push({ role: 'assistant', content: liaisonResponse });

    res.json({
      id: `chatcmpl-${uuidv4()}`,
      object: 'chat.completion',
      created: Math.floor(Date.now() / 1000),
      model: model || 'lia-bridge',
      choices: [{
        index: 0,
        message: { role: 'assistant', content: liaisonResponse },
        finish_reason: 'stop',
      }],
      usage: {
        prompt_tokens: lastMsg.length,
        completion_tokens: liaisonResponse.length,
        total_tokens: lastMsg.length + liaisonResponse.length,
      },
    });
  } catch (err) {
    log('ERROR', { error: err.message, stack: err.stack?.slice(0, 500) });
    res.status(500).json({ error: { message: err.message, type: 'server_error' } });
  }
});

// ── Conversation Management ────────────────────────────────────

app.get('/v1/conversations/:id', (req, res) => {
  const id = sanitizeInput(req.params.id, 64);
  const conv = conversations.get(id);
  if (!conv) {
    return res.status(404).json({ error: { message: 'Conversation not found', type: 'not_found_error' } });
  }
  conv.lastAccess = Date.now();
  res.json({ conversation_id: id, messages: conv.messages });
});

app.delete('/v1/conversations/:id', (req, res) => {
  const id = sanitizeInput(req.params.id, 64);
  const deleted = conversations.delete(id);
  res.json({ deleted });
});

// ── Bridge to Lia API (Hardened) ──────────────────────────────

// Validate LIA_API is a safe URL
function validateLiaApiUrl(url) {
  try {
    const parsed = new URL(url);
    // Only allow HTTP/HTTPS, localhost/127.0.0.1 or configured hosts
    const allowedHosts = ['localhost', '127.0.0.1', '0.0.0.0'];
    const envHosts = (process.env.LIA_API_ALLOWED_HOSTS || '').split(',').filter(Boolean);
    const allAllowed = [...allowedHosts, ...envHosts];
    
    if (!allAllowed.includes(parsed.hostname)) {
      // Allow if explicitly configured via env
      if (!process.env.LIA_API_ALLOW_ANY_HOST) {
        return false;
      }
    }
    return parsed.protocol === 'http:' || parsed.protocol === 'https:';
  } catch {
    return false;
  }
}

if (!validateLiaApiUrl(LIA_API)) {
  console.error(`[SECURITY] Invalid LIA_API_URL: ${LIA_API}. Set LIA_API_ALLOW_ANY_HOST=true to override.`);
  process.exit(1);
}

async function callLiaAPI(system, userMsg, history) {
  const sanitizedMsg = sanitizeInput(userMsg, 2000);
  
  // Check for commands (but don't execute shell commands!)
  const cmd = parseCommand(sanitizedMsg);
  if (cmd) {
    return executeCommand(cmd);
  }

  log('LIA_QUERY', { message: sanitizedMsg.slice(0, 200) });

  try {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 5000);
    
    const resp = await fetch(`${LIA_API}/status`, { 
      signal: controller.signal,
      headers: { 'User-Agent': 'lia-groq-bridge/1.0' }
    });
    clearTimeout(timeout);
    
    if (!resp.ok) {
      throw new Error(`LIA API returned ${resp.status}`);
    }
    
    const status = await resp.json();

    const balanceStr = (status.balances || [])
      .filter((b) => b.total > 0 || b.free > 0)
      .slice(0, 5)
      .map((b) => `${b.asset}: ${b.free} (${b.usdValue ? '$' + b.usdValue.toFixed(2) : 'N/A'})`)
      .join(', ');

    return `I'm connected to the trading system. Here's your current status:\n\nExchange: ${sanitizeInput(status.exchange || 'unknown')}\nBot Status: ${sanitizeInput(status.status || 'unknown')}\nCoinbase: ${status.coinbaseConfigured ? 'Connected' : 'Not configured'}\n\nTop Balances:\n${balanceStr || 'No active balances'}\n\nI can help you:\n- Check your portfolio (say "check my balance")\n- Execute trades (say "buy 0.01 BTC")\n- Sweep profits (say "send profits to Coinbase")\n- Run system commands (say "run: ls -la")\n- Save skills via the Skill Bridge panel\n\nHow can I assist you today?`;
  } catch (err) {
    log('LIA_API_ERROR', { error: err.message });
    return `I'm having trouble connecting to the trading system at ${LIA_API}. Make sure the bot API is running.\n\nError: ${sanitizeInput(err.message)}`;
  }
}

function parseCommand(msg) {
  const lower = msg.toLowerCase().trim();

  // Only allow specific safe commands - NO shell execution
  const safePatterns = [
    [/check balance|show portfolio|what do i have|my balance/i, 'GET /status'],
    [/show positions|list positions|my positions|open positions|pnl|profit/i, 'GET /positions'],
    [/sweep|send profits|route to coinbase/i, 'POST /sweep {"asset":"USDT"}'],
    [/buy (\d+\.?\d*) (\w+)/i, 'TRADE BUY'],
    [/sell (\d+\.?\d*) (\w+)/i, 'TRADE SELL'],
  ];

  for (const [pattern, action] of safePatterns) {
    if (pattern.test(lower)) {
      return action;
    }
  }

  return null;
}

async function executeCommand(cmd) {
  log('CMD', { command: cmd });

  // Only allow GET/POST to LIA_API - NO SHELL EXECUTION
  if (cmd.startsWith('GET ')) {
    const endpoint = sanitizeInput(cmd.slice(4), 100);
    // Validate endpoint is safe
    if (!/^\/[a-zA-Z0-9_\-/]*$/.test(endpoint)) {
      return `Invalid endpoint: ${endpoint}`;
    }
    try {
      const controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), 10000);
      const resp = await fetch(`${LIA_API}${endpoint}`, { 
        signal: controller.signal,
        headers: { 'User-Agent': 'lia-groq-bridge/1.0' }
      });
      clearTimeout(timeout);
      const data = await resp.json();
      return `Result of ${endpoint}:\n\`\`\`json\n${JSON.stringify(data, null, 2).slice(0, 2000)}\n\`\`\``;
    } catch (err) {
      return `Error fetching ${endpoint}: ${sanitizeInput(err.message)}`;
    }
  }

  if (cmd.startsWith('POST ')) {
    const parts = cmd.slice(5);
    const spaceIdx = parts.indexOf(' ');
    let endpoint, bodyStr;
    if (spaceIdx > 0 && parts[spaceIdx + 1] === '{') {
      endpoint = sanitizeInput(parts.slice(0, spaceIdx), 100);
      bodyStr = parts.slice(spaceIdx);
    } else {
      endpoint = sanitizeInput(parts, 100);
      bodyStr = '{}';
    }
    
    if (!/^\/[a-zA-Z0-9_\-/]*$/.test(endpoint)) {
      return `Invalid endpoint: ${endpoint}`;
    }
    
    try {
      const body = JSON.parse(bodyStr);
      const controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), 15000);
      const resp = await fetch(`${LIA_API}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'User-Agent': 'lia-groq-bridge/1.0' },
        body: JSON.stringify(body),
        signal: controller.signal,
      });
      clearTimeout(timeout);
      const data = await resp.json();
      return `Executed POST ${endpoint}:\n\`\`\`json\n${JSON.stringify(data, null, 2).slice(0, 2000)}\n\`\`\``;
    } catch (err) {
      return `Error executing POST ${endpoint}: ${sanitizeInput(err.message)}`;
    }
  }

  if (cmd.startsWith('TRADE ')) {
    const parts = cmd.split(' ');
    const side = parts[1]?.toLowerCase() || 'buy';
    return `To place a ${side} order, I need to know which symbol and amount. Try something like: "${side} 0.01 BTC"`;
  }

  // REMOVED: Shell command execution via /exec endpoint
  return `Command not recognized. Available: check balance, show positions, sweep profits, buy/sell <amount> <symbol>`;
}

// ── WebSocket Handler ──────────────────────────────────────────

wss.on('connection', (ws, req) => {
  const clientIp = req.socket.remoteAddress;
  log('WS_CONNECT', { ip: clientIp });
  
  ws.send(JSON.stringify({ type: 'connected', message: 'Connected to Lia Groq Bridge' }));

  ws.on('message', async (data) => {
    if (!checkWsRateLimit(ws)) {
      ws.send(JSON.stringify({ type: 'error', message: 'Rate limit exceeded' }));
      return;
    }
    
    try {
      const msg = JSON.parse(data.toString());
      if (msg.type === 'chat' && msg.messages) {
        if (!validateMessageArray(msg.messages)) {
          ws.send(JSON.stringify({ type: 'error', message: 'Invalid message format' }));
          return;
        }
        const lastMsg = msg.messages[msg.messages.length - 1]?.content || '';
        const systemMsg = sanitizeInput(msg.system || 'You are Lia, an AI trading assistant.', 500);
        const response = await callLiaAPI(systemMsg, lastMsg, msg.messages);
        ws.send(JSON.stringify({ type: 'response', content: response, conversation_id: sanitizeInput(msg.conversation_id || '', 64) }));
      }
    } catch (err) {
      log('WS_ERROR', { error: err.message });
      ws.send(JSON.stringify({ type: 'error', message: sanitizeInput(err.message) }));
    }
  });

  ws.on('close', () => {
    log('WS_DISCONNECT', { ip: clientIp });
  });

  ws.on('error', (err) => {
    log('WS_ERROR', { error: err.message });
  });
});

// ─── Coordination Client ────────────────────────────────────────

async function initCoordinationClient() {
  if (!COORD_SECRET) {
    console.log('[coord] COORD_SECRET not set, skipping coordination server connection');
    return;
  }
  
  try {
    coordinationClient = createLiaGroqCoordinationClient({
      serverUrl: COORD_SERVER_URL,
      agentId: COORD_AGENT_ID,
      secret: COORD_SECRET,
      capabilities: ['trading', 'chat', 'api', 'websocket', 'market-data']
    });
    
    console.log(`[coord] Connecting to coordination server at ${COORD_SERVER_URL}...`);
    await coordinationClient.connect();
    console.log(`[coord] Connected as ${COORD_AGENT_ID}`);
    
    // Subscribe to relevant channels
    await coordinationClient.subscribe('trading');
    await coordinationClient.subscribe('market-data');
    await coordinationClient.subscribe('broadcast');
    
    // Handle incoming coordination messages
    coordinationClient.on('session_message', (msg) => {
      log('COORD_SESSION_MSG', { from: msg.from, sessionId: msg.sessionId });
    });
    
    coordinationClient.on('direct', (msg) => {
      log('COORD_DIRECT_MSG', { from: msg.from, payload: msg.payload });
    });
    
    coordinationClient.on('broadcast', (msg) => {
      log('COORD_BROADCAST', { from: msg.from, payload: msg.payload });
    });
    
    coordinationClient.on('disconnect', () => {
      console.log('[coord] Disconnected from coordination server');
    });
    
    coordinationClient.on('error', (err) => {
      console.error('[coord] Error:', err.message);
    });
    
    // Announce bridge capabilities
    await coordinationClient.broadcast({
      type: 'bridge_ready',
      bridge: 'lia-groq-bridge',
      agentId: COORD_AGENT_ID,
      capabilities: ['trading', 'chat', 'market-data', 'websocket'],
      liaApi: LIA_API
    });
    
  } catch (e) {
    console.error('[coord] Failed to connect to coordination server:', e.message);
  }
}

// ─── Start Server ───────────────────────────────────────────────

const startServer = async () => {
  // Initialize coordination client
  await initCoordinationClient();
  
  if (TLS_CERT && TLS_KEY) {
    try {
      const https = await import('https');
      const cert = readFileSync(TLS_CERT);
      const key = readFileSync(TLS_KEY);
      https.createServer({ cert, key }, app).listen(PORT, '0.0.0.0', () => {
        console.log(`Lia Groq Bridge (HTTPS) running on https://localhost:${PORT}`);
        console.log(`Coordination: ${COORD_SERVER_URL}`);
      });
      return;
    } catch (err) {
      console.error('Failed to start HTTPS server:', err.message);
      process.exit(1);
    }
  }
  
  server.listen(PORT, '0.0.0.0', () => {
    console.log(`Lia Groq Bridge running on http://localhost:${PORT}`);
    console.log(`OpenAI-compatible: POST http://localhost:${PORT}/v1/chat/completions`);
    console.log(`Proxying to Lia API at: ${LIA_API}`);
    console.log(`WebSocket: ws://localhost:${PORT}/ws`);
    console.log(`Coordination: ${COORD_SERVER_URL}`);
    if (ADMIN_TOKEN) {
      console.log(`Admin endpoints enabled (X-Admin-Token required)`);
    }
  });
};

startServer();

export { app, server };