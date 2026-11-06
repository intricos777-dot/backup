// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import express from 'express';
import rateLimit from 'express-rate-limit';
import { loadConfig, logger } from '../config/default.js';
import { CoinbaseExchange } from '../exchanges/coinbase.js';
import { CoinbaseSink } from '../sinks/coinbase.js';
import { faucetManager } from '../faucets/manager.js';
import { writeFileSync, mkdirSync, existsSync, readFileSync, appendFileSync, readdirSync } from 'fs';
import { exec } from 'child_process';
import { promisify } from 'util';

const execAsync = promisify(exec);
import { join } from 'path';
import ws from 'ws';
const WebSocketServer = (ws as any).Server;

const SKILLS_DIR = join(process.env.HOME || '/tmp', '.opencode/skills');
const LOG_DIR = join(process.env.HOME || '/tmp', '.opencode/agent-logs');

function ensureDir(dir: string) {
  if (!existsSync(dir)) mkdirSync(dir, { recursive: true });
}

export async function startServer(port = 4123): Promise<void> {
  const config = loadConfig();
  const exchange = new CoinbaseExchange(config.coinbase);
  const coinbase = new CoinbaseSink(config.coinbase);
  await coinbase.init();

  const app = express();
  const API_KEY = process.env.BOT_API_KEY;
  app.use(express.json({ limit: '1mb' }));

  // ── Security middleware ──────────────────────────────────────────────
  // Require API key for all mutating + exec endpoints. If BOT_API_KEY is
  // set in the environment, clients must send `Authorization: Bearer <key>`.
  // When BOT_API_KEY is unset (dev fallback), the server still starts but
  // logs a warning and rejects /exec unconditionally (defense in depth).
  const requireAuth = (req: any, res: any, next: any) => {
    if (!API_KEY) {
      logger.warn('BOT_API_KEY not set — /exec disabled, all mutating routes open (dev mode)');
      // In dev without API key: allow read endpoints, block exec
      if (req.path === '/exec') {
        res.status(503).json({ error: 'Executor disabled: set BOT_API_KEY' });
        return;
      }
      next();
      return;
    }
    const auth = req.headers.authorization || '';
    const token = auth.startsWith('Bearer ') ? auth.slice(7) : '';
    if (token !== API_KEY) {
      logger.warn(`Unauthorized API access from ${req.ip} to ${req.path}`);
      res.status(401).json({ error: 'Unauthorized' });
      return;
    }
    next();
  };

  // Rate limiting: 30 req/min globally, 5/min for /exec
  const limiter = rateLimit({ windowMs: 60_000, max: 30, standardHeaders: true, legacyHeaders: false });
  const execLimiter = rateLimit({ windowMs: 60_000, max: 5, standardHeaders: true, legacyHeaders: false });
  app.use(limiter);

  app.get('/status', async (_req, res) => {
    try {
      const balances = await exchange.fetchBalance();
      const totalUsd = await exchange.fetchTotalUsdValue();
      const staked = balances.filter((b) => b.staked > 0);
      const available = balances.filter((b) => b.free > 0 && b.staked === 0);
      res.json({
        status: 'running',
        exchange: exchange.name(),
        totalUsdValue: totalUsd,
        balances,
        available,
        staked,
        coinbaseConfigured: !!config.coinbase.apiKey,
        openseaConfigured: false,
        timestamp: new Date().toISOString(),
      });
    } catch (err: any) {
      res.status(503).json({ status: 'error', message: err.message });
    }
  });

  app.get('/status-public', async (_req, res) => {
    try {
      const faucetBalances = await faucetManager.getAllBalances();
      let faucetTotalUsd = 0;
      for (const [faucetId, balances] of Object.entries(faucetBalances)) {
        if (Array.isArray(balances)) {
          for (const bal of balances) {
            if (bal.currency === 'BTC' && bal.balance > 0) {
              faucetTotalUsd += bal.balance * 65000;
            }
          }
        }
      }
      res.json({
        status: 'running',
        faucetTotalUsd,
        faucetBalances,
        coinbaseConfigured: !!config.coinbase.apiKey,
        timestamp: new Date().toISOString(),
      });
    } catch (err: any) {
      res.status(503).json({ status: 'error', message: err.message });
    }
  });

  app.get('/balances', async (_req, res) => {
    try {
      const balances = await exchange.fetchBalance();
      const tradablePairs = await exchange.fetchTradablePairs(
        balances.filter((b) => b.free > 0).map((b) => b.asset),
      );
      res.json({
        balances,
        tradablePairs,
        totalUsdValue: await exchange.fetchTotalUsdValue(),
      });
    } catch (err: any) {
      res.status(500).json({ error: err.message });
    }
  });

  app.get('/discover', async (_req, res) => {
    try {
      const allBalances = await exchange.fetchBalance();
      const unstaked = allBalances.filter((b) => b.free > 0 && b.staked === 0);
      const staked = allBalances.filter((b) => b.staked > 0);
      const pairs = await exchange.fetchTradablePairs(
        unstaked.map((b) => b.asset),
      );
      res.json({
        allBalances,
        unstaked,
        staked,
        tradablePairs: pairs,
        totalUsdValue: await exchange.fetchTotalUsdValue(),
        exchange: exchange.name(),
      });
    } catch (err: any) {
      res.status(500).json({ error: err.message });
    }
  });

  app.get('/positions', async (_req, res) => {
    try {
      const positions = await exchange.fetchPositions();
      res.json({ positions });
    } catch (err: any) {
      res.status(500).json({ error: err.message });
    }
  });

  app.get('/ticker/:pair', async (req, res) => {
    try {
      const ticker = await exchange.fetchTicker(req.params.pair);
      res.json(ticker);
    } catch (err: any) {
      res.status(500).json({ error: err.message });
    }
  });

  app.post('/trade', requireAuth, async (req, res) => {
    try {
      const { symbol, side, type, amount, price } = req.body;
      const order = await exchange.createOrder(
        symbol,
        side,
        type || 'market',
        amount,
        price,
      );
      res.json({ success: true, order });
    } catch (err: any) {
      res.status(500).json({ success: false, error: err.message });
    }
  });

  app.post('/sweep', requireAuth, async (req, res) => {
    try {
      const asset = req.body.asset || 'ETH';
      const balances = await exchange.fetchBalance();
      const holding = balances.find((b: any) => b.asset === asset);
      if (!holding || holding.free < 1) {
        res.json({ swept: false, reason: 'No balance to sweep' });
        return;
      }
      const result = await coinbase.sendProfit(asset, holding.free);
      res.json({ swept: true, ...result });
    } catch (err: any) {
      res.status(500).json({ swept: false, error: err.message });
    }
  });

  app.post('/skill', requireAuth, (req, res) => {
    try {
      const { name, description, content, source } = req.body;
      if (!name || !content) {
        res.status(400).json({ error: 'name and content are required' });
        return;
      }
      const safeName = name.toLowerCase().replace(/[^a-z0-9-]/g, '-').slice(0, 64);
      const skillDir = join(SKILLS_DIR, safeName);
      ensureDir(skillDir);
      const desc = description || `Skill auto-created from ${source || 'agent'} input.`;
      const skillMd = `---
name: ${safeName}
description: >
  ${desc}
---

${content}
`;
      writeFileSync(join(skillDir, 'SKILL.md'), skillMd);
      logger.info(`Skill created: ${safeName}`);
      res.json({ success: true, skill: safeName, path: skillDir });
    } catch (err: any) {
      res.status(500).json({ error: err.message });
    }
  });

app.get('/mining-stats', (_req, res) => {
    try {
      const statsPath = join(process.env.HOME || '/tmp', '.opencode/agent-logs/mining-stats.json');
      if (existsSync(statsPath)) {
        const content = readFileSync(statsPath, 'utf-8');
        res.json(JSON.parse(content));
      } else {
        res.json({ type: 'mining_stats', miners: {}, timestamp: new Date().toISOString() });
      }
    } catch (err: any) {
      res.status(500).json({ error: err.message });
    }
  });

  app.post('/agent-message', requireAuth, (req, res) => {
    try {
      const { role, content, source } = req.body;
      if (!role || !content) {
        res.status(400).json({ error: 'role and content are required' });
        return;
      }
      ensureDir(LOG_DIR);
      const logFile = join(LOG_DIR, `${source || 'lia'}.log`);
      const entry = JSON.stringify({
        role,
        content,
        source: source || 'lia',
        timestamp: new Date().toISOString(),
      }) + '\n';
      appendFileSync(logFile, entry);
      res.json({ success: true, logged: true });
    } catch (err: any) {
      res.status(500).json({ error: err.message });
    }
  });

  const CMD_TIMEOUT_MS = 30_000;
  const CMD_BLOCKLIST = [
    /rm\s+-rf\s+\//, /mkfs\./, /dd\s+if=/, /:\(\)\s*\{/, /chmod\s+-R\s+777\s+\//,
    /wget\s+.*\|/, /curl\s+.*\|/, />\s*\/dev\/(sda|sdb|sdc|nvme)/,
  ];
  app.post('/exec', requireAuth, execLimiter, async (req, res) => {
    try {
      const { command, cwd, timeout } = req.body;
      if (!command || typeof command !== 'string') {
        res.status(400).json({ error: 'command (string) is required' });
        return;
      }
      const cmd = command.trim();
      for (const pattern of CMD_BLOCKLIST) {
        if (pattern.test(cmd)) {
          logger.warn(`Blocked dangerous command from ${req.ip}: ${cmd.slice(0, 200)}`);
          res.status(403).json({ error: 'Command blocked for safety', command: cmd.slice(0, 200) });
          return;
        }
      }
      const cmdTimeout = Math.min(timeout || CMD_TIMEOUT_MS, 60_000);
      const workDir = cwd || process.env.HOME || '/tmp';
      const start = Date.now();
      const { stdout, stderr } = await execAsync(cmd, {
        timeout: cmdTimeout,
        maxBuffer: 1024 * 1024,
        cwd: workDir,
        env: { ...process.env, PATH: process.env.PATH || '/usr/local/bin:/usr/bin:/bin' },
      });
      const elapsed = Date.now() - start;
      const output = {
        command: cmd,
        cwd: workDir,
        stdout: stdout.slice(0, 50_000),
        stderr: stderr.slice(0, 10_000),
        exitCode: 0,
        elapsed,
        truncated: stdout.length > 50_000 || stderr.length > 10_000,
      };
      logger.info(`Exec: "${cmd.slice(0, 80)}" (${elapsed}ms, exit=0)`);
      res.json(output);
    } catch (err: any) {
      const elapsed = (err as any).killed ? CMD_TIMEOUT_MS : 0;
      const output = {
        command: (req.body as any)?.command?.slice(0, 200) || 'unknown',
        stdout: (err as any).stdout?.slice(0, 50_000) || '',
        stderr: (err as any).stderr?.slice(0, 10_000) || ((err as any).killed ? 'Command timed out' : (err as any).message),
        exitCode: (err as any).code ?? -1,
        elapsed,
        killed: (err as any).killed || false,
        truncated: ((err as any).stdout?.length || 0) > 50_000,
      };
      logger.warn(`Exec failed: "${output.command.slice(0, 80)}" (${output.exitCode})`);
      res.json(output);
    }
  });

  app.get('/skills', (_req, res) => {
    try {
      ensureDir(SKILLS_DIR);
      const entries = readdirSync(SKILLS_DIR, { withFileTypes: true });
      const skills = entries
        .filter((e) => e.isDirectory())
        .map((e) => {
          const skillPath = join(SKILLS_DIR, e.name, 'SKILL.md');
          return { name: e.name, exists: existsSync(skillPath) };
        });
      res.json({ skills });
    } catch (err: any) {
      res.status(500).json({ error: err.message });
    }
  });

  app.get('/config', (_req, res) => {
    res.json({
      exchange: config.bot.exchange,
      strategy: config.bot.strategy,
      gridLevels: config.bot.gridLevels,
      gridSpreadPct: config.bot.gridSpreadPct,
      maxPositionSizeUsdt: config.bot.maxPositionSizeUsdt,
      minProfitThresholdUsdt: config.bot.minProfitThresholdUsdt,
      tradeIntervalMinutes: config.bot.tradeIntervalMinutes,
      profitAsset: config.bot.profitAsset,
      autoDiscoverAssets: config.bot.autoDiscoverAssets,
      excludeStaked: config.bot.excludeStaked,
      maxActivePairs: config.bot.maxActivePairs,
      capitalAllocationPct: config.bot.capitalAllocationPct,
      coinbaseConfigured: !!config.coinbase.apiKey,
    });
  });

  app.get('/faucet/balances', async (_req, res) => {
    try {
      const balances = await faucetManager.getAllBalances();
      res.json(balances);
    } catch (err: any) {
      res.status(500).json({ error: err.message });
    }
  });

  const server = app.listen(port, '127.0.0.1', () => {
    logger.info(`Bot API server running on http://localhost:${port}`);
    logger.info('Endpoints: GET /status, GET /balances, GET /discover, GET /positions, POST /trade, POST /sweep, POST /skill, POST /agent-message, POST /exec, GET /skills, GET /config, GET /faucet/balances');
    logger.info('WebSocket: ws://localhost:' + port + '/ws for real-time market data');
  });

  server.on('error', (err: any) => {
    logger.error(`Server error: ${err.message}`);
  });

  server.on('listening', () => {
    const addr = server.address();
    logger.info(`Server listening on ${JSON.stringify(addr)}`);
  });

  const wss = new WebSocketServer({ server, path: '/ws' });

  const subscribersMap = new Map<string, Set<any>>();
  
  if (!subscribersMap.has('skills')) {
    subscribersMap.set('skills', new Set());
  }
  if (!subscribersMap.has('agent-messages')) {
    subscribersMap.set('agent-messages', new Set());
  }

  wss.on('connection', (ws: any) => {
    logger.info('WebSocket client connected');

    ws.on('message', (data: Buffer) => {
      try {
        const msg = JSON.parse(data.toString());
        if (msg.type === 'subscribe' && Array.isArray(msg.symbols)) {
          msg.symbols.forEach((symbol: string) => {
            if (!subscribersMap.has(symbol)) {
              subscribersMap.set(symbol, new Set());
            }
            subscribersMap.get(symbol)!.add(ws);
            ws.send(JSON.stringify({ type: 'subscribed', symbol }));
          });
        }
      } catch (e) {
        ws.send(JSON.stringify({ type: 'error', message: 'Invalid message format' }));
      }
    });

    ws.on('close', () => {
      subscribersMap.forEach((set) => set.delete(ws));
      logger.info('WebSocket client disconnected');
    });
  });

  setInterval(async () => {
    for (const [sym, subscribers] of subscribersMap) {
      if (subscribers.size === 0) continue;
      try {
        const ticker = await exchange.fetchTicker(sym);
        const data = JSON.stringify({ type: 'ticker', ...ticker });
        subscribers.forEach((ws) => { if (ws.readyState === 1) ws.send(data); });
      } catch (e) {
        const subscribers = subscribersMap.get(sym);
        if (subscribers) {
          subscribers.forEach((ws) => { if (ws.readyState === 1) ws.send(JSON.stringify({ type: 'error', symbol: sym, message: String(e) })); });
        }
      }
    }
  }, 5000);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const port = Number(process.env.PORT || 4123);
  startServer(port);
}
