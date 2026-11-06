// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// BCH faucet HTTP API + static frontend.
// Endpoints are dictated by bch-faucet-web/index.html (the recovered frontend):
//   GET  /api/status
//   POST /api/claim   { address }
//   GET  /api/donate
//   GET  /api/health
// Any other path falls through to the static frontend.

import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { join, resolve, normalize, extname } from 'node:path';
import { fileURLToPath } from 'node:url';

import { loadConfig } from './config.js';
import { Ledger } from './ledger.js';
import { BchNode, RpcError } from './rpc.js';
import { isValidBchAddress } from './cashaddr.js';
import { Sweeper } from './sweeper.js';

const __dirname = fileURLToPath(new URL('.', import.meta.url));

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.ico': 'image/x-icon',
  '.webmanifest': 'application/manifest+json',
};

const LEVELS = { error: 0, warn: 1, info: 2, debug: 3 };

function makeLogger(level) {
  const max = LEVELS[level] ?? 2;
  const emit = (lvl, msg, extra) => {
    if ((LEVELS[lvl] ?? 2) > max) return;
    const line = { ts: new Date().toISOString(), lvl, msg, ...extra };
    process.stdout.write(JSON.stringify(line) + '\n');
  };
  return {
    error: (m, e) => emit('error', m, e ? { err: String(e?.message ?? e) } : undefined),
    warn: (m, e) => emit('warn', m, e ? { err: String(e?.message ?? e) } : undefined),
    info: (m, e) => emit('info', m, e ? { data: e } : undefined),
    debug: (m, e) => emit('debug', m, e ? { data: e } : undefined),
  };
}

/** Simple fixed-window rate limiter, keyed by client IP. */
class RateLimiter {
  constructor({ windowMs = 3600_000, max = 60 } = {}) {
    this.windowMs = windowMs;
    this.max = max;
    this.hits = new Map();
  }
  check(key) {
    const now = Date.now();
    const cur = this.hits.get(key);
    if (!cur || now - cur.start >= this.windowMs) {
      this.hits.set(key, { start: now, n: 1 });
      return { ok: true, remaining: this.max - 1 };
    }
    cur.n += 1;
    if (cur.n > this.max) {
      return { ok: false, retryAfterMs: this.windowMs - (now - cur.start) };
    }
    return { ok: true, remaining: this.max - cur.n };
  }
}

export function createApp(cfg, { node, ledger, log, startedAt = Date.now() } = {}) {
  const publicDir = resolve(cfg.publicDir);
  const limiter = new RateLimiter({ windowMs: 3600_000, max: cfg.maxClaimPerHour });
  const sweeper = new Sweeper({ cfg, ledger, node, log });
  const walletAddrCache = { value: null, at: 0 };

  async function walletAddress() {
    if (walletAddrCache.value && Date.now() - walletAddrCache.at < 60_000) {
      return walletAddrCache.value;
    }
    // Prefer an explicitly labelled receive address; fall back to a new one.
    let list = [];
    try {
      list = await node.call('listlabels', ['faucet']);
    } catch {
      list = [];
    }
    if (list && list.length) {
      const info = await node.getRawAddress(list[0]);
      const addr = info?.address ?? list[0];
      walletAddrCache.value = addr;
      walletAddrCache.at = Date.now();
      return addr;
    }
    const addr = await node.getNewAddress('faucet');
    walletAddrCache.value = addr;
    walletAddrCache.at = Date.now();
    return addr;
  }

  async function statusPayload() {
    const s = ledger.stats();
    let balance = 0;
    let chain = null;
    let rpcOk = true;
    try {
      balance = await node.getBalance(cfg.walletAccount, 0);
      chain = await node.getBlockchainInfo();
    } catch (e) {
      rpcOk = false;
      log.error('status rpc failed', e);
    }
    const addr = rpcOk ? await walletAddress().catch(() => null) : null;
    return {
      walletAddress: addr || '—',
      balance: Number(balance) || 0,
      totalClaimed: s.claimedBch,
      totalClaims: s.claims,
      totalSwept: s.sweptBch,
      communityFund: Number(balance) || 0,
      uptime: formatUptime(Date.now() - startedAt),
      houseEdge: cfg.houseEdge,
      minClaim: cfg.minClaimBch,
      sweepThreshold: cfg.sweepThresholdBch,
      // Diagnostics (not consumed by the frontend, useful for health checks).
      chain: chain ? { blocks: chain.blocks, chain: chain.chain } : null,
      rpcOk,
      uniqueAddresses: s.addresses,
    };
  }

  function formatUptime(ms) {
    const s = Math.floor(ms / 1000);
    const d = Math.floor(s / 86400);
    const h = Math.floor((s % 86400) / 3600);
    const m = Math.floor((s % 3600) / 60);
    const sec = s % 60;
    if (d) return `${d}d ${h}h`;
    if (h) return `${h}h ${m}m`;
    if (m) return `${m}m ${sec}s`;
    return `${sec}s`;
  }

  const server = createServer(async (req, res) => {
    const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
    const path = url.pathname;
    const started = Date.now();
    res.on('finish', () => {
      log.debug('req', { method: req.method, path, status: res.statusCode, ms: Date.now() - started });
    });

    try {
      if (path === '/api/health') {
        let ok = true;
        try {
          await node.getBlockchainInfo();
        } catch {
          ok = false;
        }
        return json(res, ok ? 200 : 503, {
          ok,
          uptime: formatUptime(Date.now() - startedAt),
          ledger: ledger.stats(),
        });
      }

      if (path === '/api/status' && req.method === 'GET') {
        return json(res, 200, await statusPayload());
      }

      if (path === '/api/donate' && req.method === 'GET') {
        const addr = await walletAddress();
        return json(res, 200, { address: addr, minimum: cfg.donationMinimumBch });
      }

      if (path === '/api/claim' && req.method === 'POST') {
        return await handleClaim(req, res);
      }

      if (path.startsWith('/api/')) {
        return json(res, 404, { success: false, error: 'Unknown endpoint' });
      }

      return await serveStatic(path, res, publicDir);
    } catch (err) {
      if (err instanceof RpcError) {
        log.error('rpc error', err);
        return json(res, 502, { success: false, error: 'Faucet wallet RPC unavailable' });
      }
      log.error('unhandled', err);
      return json(res, 500, { success: false, error: 'Internal error' });
    }
  });

  async function handleClaim(req, res) {
    const ip = clientIp(req, cfg);
    const rl = limiter.check(ip);
    if (!rl.ok) {
      res.setHeader('Retry-After', Math.ceil(rl.retryAfterMs / 1000));
      return json(res, 429, { success: false, error: 'Rate limit exceeded. Try again later.' });
    }

    let body;
    try {
      body = await readJsonBody(req, 4096);
    } catch (e) {
      return json(res, 400, { success: false, error: `Bad request body: ${e.message}` });
    }
    const address = String(body?.address ?? '').trim();
    if (!address) return json(res, 400, { success: false, error: 'Address is required.' });
    if (!isValidBchAddress(address)) {
      return json(res, 400, { success: false, error: 'That does not look like a valid BCH address.' });
    }

    const gate = ledger.checkCooldown(address);
    if (!gate.ok) {
      return json(res, 429, {
        success: false,
        error: 'This address already claimed. Come back later.',
        nextClaimAt: gate.nextClaimAt,
      });
    }

    // Money bounds. Deliberately after the cheap checks (they cost nothing and
    // shed load) and before any RPC: once this passes, the request is
    // authorised to spend real money, so it must not be reachable by a caller
    // who is merely rate-limit-clean.
    const budget = ledger.checkBudget(address, cfg.minClaimBch);
    if (!budget.ok) {
      const msg = budget.reason === 'daily-ceiling'
        ? 'Faucet has reached its daily payout limit. Try again tomorrow.'
        : 'This address has reached its lifetime claim limit.';
      log.warn('claim refused by budget', { address, ...budget });
      return json(res, 429, {
        success: false,
        error: msg,
        reason: budget.reason,
        // Report the ceiling, never the remaining balance of the shared pot:
        // that figure tells an abuser how much is left to take.
        dailyCeilingBch: budget.ceilingBch ?? undefined,
        lifetimeCapBch: budget.capBch ?? undefined,
      });
    }

    const amount = cfg.minClaimBch;
    // Charge the house edge against the payout.
    const net = Number((amount * (1 - cfg.houseEdge)).toFixed(8));

    // Sufficient-funds gate before we touch the wallet.
    const balance = await node.getBalance(cfg.walletAccount, 0);
    if (Number(balance) < amount) {
      return json(res, 503, {
        success: false,
        error: 'Faucet is out of funds. Please donate to refill it.',
      });
    }

    const txid = await node.sendToAddress(address, net);
    ledger.recordClaim(address, net, txid);
    log.info('claim paid', { address, amount: net, txid });

    // Opportunistic sweep; never blocks the claim response.
    sweeper.maybeSweep().catch((e) => log.warn('sweep failed', e));

    return json(res, 200, { success: true, amount: net, txid });
  }

  server.sweeper = sweeper;
  return { server, sweeper };
}

function clientIp(req, cfg) {
  if (cfg.trustProxy) {
    const fwd = req.headers['x-forwarded-for'];
    if (typeof fwd === 'string' && fwd.length) return fwd.split(',')[0].trim();
  }
  return req.socket.remoteAddress || 'unknown';
}

function readJsonBody(req, limit = 4096) {
  return new Promise((resolvePromise, reject) => {
    let size = 0;
    const chunks = [];
    req.on('data', (c) => {
      size += c.length;
      if (size > limit) {
        reject(new Error('payload too large'));
        req.destroy();
        return;
      }
      chunks.push(c);
    });
    req.on('end', () => {
      const raw = Buffer.concat(chunks).toString('utf8');
      if (!raw.trim()) return resolvePromise({});
      try {
        resolvePromise(JSON.parse(raw));
      } catch {
        reject(new Error('invalid JSON'));
      }
    });
    req.on('error', reject);
  });
}

function json(res, status, payload) {
  const body = JSON.stringify(payload);
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(body),
    'Cache-Control': 'no-store',
  });
  res.end(body);
}

async function serveStatic(path, res, publicDir) {
  const rel = path === '/' ? '/index.html' : path;
  const target = join(publicDir, normalize(rel).replace(/^(\.\.[/\\])+/, ''));
  if (!target.startsWith(publicDir)) {
    res.writeHead(403).end('Forbidden');
    return;
  }
  try {
    const st = await stat(target);
    if (!st.isFile()) throw new Error('not a file');
    const buf = await readFile(target);
    res.writeHead(200, {
      'Content-Type': MIME[extname(target).toLowerCase()] ?? 'application/octet-stream',
      'Content-Length': buf.length,
      'Cache-Control': extname(target) === '.html' ? 'no-cache' : 'public, max-age=300',
    });
    res.end(buf);
  } catch {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Not found');
  }
}

export async function main() {
  const cfg = loadConfig();
  const log = makeLogger(cfg.logLevel);

  if (cfg.missing.length) {
    log.error('missing required configuration', { missing: cfg.missing });
    process.stderr.write(
      `\nCannot start: missing ${cfg.missing.join(', ')}.\n` +
      `Copy .env.example to .env and fill in the BCHN RPC credentials.\n` +
      `The BCHN node's rpcpassword is in bitcoin.conf (see bch-faucet-backup/bitcoin.conf.backup).\n\n`
    );
    process.exit(78); // EX_CONFIG
  }

  const node = new BchNode({
    url: cfg.rpcUrl,
    user: cfg.rpcUser,
    password: cfg.rpcPassword,
  });

  // Fail fast if the node is unreachable, rather than 502ing every request.
  try {
    const info = await node.getBlockchainInfo();
    log.info('connected to BCHN node', { chain: info.chain, blocks: info.blocks });
  } catch (e) {
    log.error('cannot reach BCHN node at ' + cfg.rpcUrl, e);
    process.exit(69); // EX_UNAVAILABLE
  }

  const ledger = await new Ledger(cfg.ledgerPath, {
    claimIntervalMs: cfg.claimIntervalMinutes * 60_000,
    dailyCeilingBch: cfg.dailyCeilingBch,
    addressLifetimeCapBch: cfg.addressLifetimeCapBch,
  }).load();
  ledger.markBoot();
  log.info('ledger loaded', ledger.stats());
  if (!cfg.dailyCeilingBch) {
    log.warn('NO DAILY PAYOUT CEILING — faucet will pay out without bound');
  }
  if (!cfg.addressLifetimeCapBch) {
    log.warn('NO PER-ADDRESS LIFETIME CAP — address rotation is unconstrained');
  }

  const startedAt = Date.now();
  const { server } = createApp(cfg, { node, ledger, log, startedAt });

  server.listen(cfg.port, cfg.host, () => {
    log.info('faucet listening', {
      url: `http://${cfg.host}:${cfg.port}`,
      publicDir: cfg.publicDir,
      sweepEnabled: cfg.sweepEnabled,
    });
  });

  const shutdown = (sig) => {
    log.info('shutting down', { signal: sig });
    server.close(() => process.exit(0));
    setTimeout(() => process.exit(0), 5000).unref();
  };
  process.on('SIGTERM', () => shutdown('SIGTERM'));
  process.on('SIGINT', () => shutdown('SIGINT'));
}

// Only boot when run directly, so tests can import createApp safely.
if (process.argv[1] && resolve(process.argv[1]) === resolve(fileURLToPath(import.meta.url))) {
  main().catch((err) => {
    process.stderr.write(`fatal: ${err?.stack ?? err}\n`);
    process.exit(1);
  });
}
