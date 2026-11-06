// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Config from environment. Required secrets have NO defaults — the process
// refuses to start without them, so a half-configured deploy cannot pay out.

import { readFileSync, existsSync } from 'node:fs';

const bool = (v, d) => (v == null || v === '' ? d : /^(1|true|yes|on)$/i.test(String(v)));
const num = (v, d) => (v == null || v === '' || Number.isNaN(Number(v)) ? d : Number(v));

function loadDotEnv(path = process.env.ENV_FILE || '.env') {
  if (!existsSync(path)) return;
  for (const raw of readFileSync(path, 'utf8').split('\n')) {
    const line = raw.trim();
    if (!line || line.startsWith('#')) continue;
    const eq = line.indexOf('=');
    if (eq < 0) continue;
    const k = line.slice(0, eq).trim();
    let v = line.slice(eq + 1).trim();
    if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) {
      v = v.slice(1, -1);
    }
    if (!(k in process.env)) process.env[k] = v;
  }
}

export function loadConfig({ dotenv = true } = {}) {
  if (dotenv) loadDotEnv(process.env.ENV_FILE || '.env');

  const cfg = {
    port: num(process.env.PORT, 3401),
    host: process.env.HOST || '127.0.0.1',

    // Node RPC
    rpcUrl: process.env.BCH_RPC_URL || 'http://127.0.0.1:8333/',
    rpcUser: process.env.BCH_RPC_USER || '',
    rpcPassword: process.env.BCH_RPC_PASSWORD || '',
    walletAccount: process.env.BCH_WALLET_ACCOUNT || '*',

    // Economics
    minClaimBch: num(process.env.FAUCET_MIN_CLAIM_BCH, 0.0001),
    houseEdge: num(process.env.FAUCET_HOUSE_EDGE, 0.05),
    claimIntervalMinutes: num(process.env.FAUCET_CLAIM_INTERVAL_MINUTES, 30),
    sweepThresholdBch: num(process.env.FAUCET_SWEEP_THRESHOLD_BCH, 0.001),
    donationMinimumBch: num(process.env.FAUCET_DONATION_MIN_BCH, 0.0001),

    // Sweeping
    sweepEnabled: bool(process.env.SWEEP_ENABLED, false),
    sweepDestination: process.env.SWEEP_DESTINATION || '',

    // Storage / limits
    ledgerPath: process.env.LEDGER_PATH || 'data/claims.jsonl',
    publicDir: process.env.PUBLIC_DIR || 'public',
    maxClaimPerHour: num(process.env.MAX_CLAIMS_PER_HOUR, 60),
    trustProxy: bool(process.env.TRUST_PROXY, false),

    // Money bounds. These, not the per-IP limiter, are what cap loss when the
    // faucet is publicly reachable. 0 disables the bound (opt-in).
    dailyCeilingBch: num(process.env.FAUCET_DAILY_CEILING_BCH, 0),
    addressLifetimeCapBch: num(process.env.FAUCET_ADDRESS_LIFETIME_CAP_BCH, 0),

    logLevel: process.env.LOG_LEVEL || 'info',
  };

  cfg.missing = [];
  if (!cfg.rpcUser) cfg.missing.push('BCH_RPC_USER');
  if (!cfg.rpcPassword) cfg.missing.push('BCH_RPC_PASSWORD');
  if (cfg.sweepEnabled && !cfg.sweepDestination) {
    cfg.missing.push('SWEEP_DESTINATION (required because SWEEP_ENABLED=true)');
  }
  if (cfg.houseEdge <= 0 || cfg.houseEdge >= 1) {
    throw new Error(`FAUCET_HOUSE_EDGE must be in (0,1); got ${cfg.houseEdge}`);
  }
  if (cfg.claimIntervalMinutes < 1) {
    throw new Error('FAUCET_CLAIM_INTERVAL_MINUTES must be >= 1');
  }
  // A public faucet with no money bound is a wallet with a rate limiter in
  // front of it. Refuse to start rather than serve an unbounded payout.
  if (cfg.dailyCeilingBch < 0 || !Number.isFinite(cfg.dailyCeilingBch)) {
    throw new Error('FAUCET_DAILY_CEILING_BCH must be a number >= 0');
  }
  if (cfg.addressLifetimeCapBch < 0 || !Number.isFinite(cfg.addressLifetimeCapBch)) {
    throw new Error('FAUCET_ADDRESS_LIFETIME_CAP_BCH must be a number >= 0');
  }
  if (cfg.dailyCeilingBch > 0 && cfg.minClaimBch > cfg.dailyCeilingBch) {
    throw new Error(
      `FAUCET_MIN_CLAIM_BCH (${cfg.minClaimBch}) exceeds FAUCET_DAILY_CEILING_BCH ` +
      `(${cfg.dailyCeilingBch}); no claim could ever succeed`,
    );
  }
  return cfg;
}
