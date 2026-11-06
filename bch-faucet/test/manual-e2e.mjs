// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// End-to-end proof against the repo's FakeBchNode: boots the real server on
// loopback, drives real HTTP claims, and shows the money bounds refusing
// payouts. No real funds, no network beyond loopback.
//
// Run: node test/manual-e2e.mjs
import { mkdtemp, rm, readFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

import { createApp } from '../src/server.js';
import { Ledger } from '../src/ledger.js';
import { BchNode } from '../src/rpc.js';
import { FakeBchNode } from './fake-node.js';
import { mintAddr, quietLog } from './helpers.js';

const REPO = join(dirname(fileURLToPath(import.meta.url)), '..');

const fake = await new FakeBchNode({ balance: 10 }).listen();
const node = new BchNode({ url: fake.url, user: 'bch', password: 'x' });
const dir = await mkdtemp(join(tmpdir(), 'faucet-e2e-'));

const DAILY = 0.005;      // 5 claims of 0.001
const LIFETIME = 0.002;   // 2 claims per address

const cfg = {
  port: 0, host: '127.0.0.1',
  rpcUrl: '', rpcUser: 'bch', rpcPassword: 'x', walletAccount: '*',
  minClaimBch: 0.001, houseEdge: 0,          // no edge, so amounts are exact
  claimIntervalMinutes: 0,                    // cooldown off: only budgets can stop us
  sweepThresholdBch: 0.01, donationMinimumBch: 0.0001,
  sweepEnabled: false, sweepDestination: '',
  ledgerPath: join(dir, 'claims.jsonl'),
  publicDir: join(REPO, 'public'),
  maxClaimPerHour: 100000,                    // per-IP limiter deliberately wide open
  trustProxy: false, logLevel: 'error',
  dailyCeilingBch: DAILY, addressLifetimeCapBch: LIFETIME,
  missing: [],
};

const ledger = await new Ledger(cfg.ledgerPath, {
  claimIntervalMs: 0, dailyCeilingBch: DAILY, addressLifetimeCapBch: LIFETIME,
}).load();

const { server } = createApp(cfg, { node, ledger, log: quietLog });
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const base = `http://127.0.0.1:${server.address().port}`;

const claim = async (address) => {
  const res = await fetch(`${base}/api/claim`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ address }),
  });
  return { status: res.status, body: await res.json() };
};

console.log('=== the attack: 8 fresh addresses, one request each ===');
console.log('per-IP limiter is wide open (100000/hr) and irrelevant: these are');
console.log('all distinct source addresses, so it never engages.\n');
let paid = 0, refused = 0;
for (let i = 0; i < 8; i++) {
  const r = await claim(mintAddr(i));
  const tag = r.status === 200 ? 'PAID ' : 'BLOCK';
  if (r.status === 200) paid++; else refused++;
  console.log(`  addr#${i}  ${tag}  ${r.status}  ${r.body.error || r.body.txid}`);
}
console.log(`\n  ${paid} paid, ${refused} refused`);

// ---------------------------------------------------------------- lifetime cap
// The daily ceiling is already exhausted, which would mask the lifetime cap.
// Reload the ledger with no daily ceiling so this control is tested on its own.
console.log('\n=== lifetime cap, isolated (no daily ceiling) ===');
const lifeLedger = await new Ledger(cfg.ledgerPath, {
  claimIntervalMs: 0, dailyCeilingBch: 0, addressLifetimeCapBch: LIFETIME,
}).load();
const lifeCfg = { ...cfg, dailyCeilingBch: 0 };
const app2 = createApp(lifeCfg, { node, ledger: lifeLedger, log: quietLog });
await new Promise((r) => app2.server.listen(0, '127.0.0.1', r));
const base2 = `http://127.0.0.1:${app2.server.address().port}`;
const claim2 = async (address) => {
  const res = await fetch(`${base2}/api/claim`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ address }),
  });
  return { status: res.status, body: await res.json() };
};

const one = mintAddr(100);
for (let i = 1; i <= 4; i++) {
  const r = await claim2(one);
  console.log(`  attempt ${i}  ${r.status === 200 ? 'PAID ' : 'BLOCK'}  ${r.status}  ${r.body.error || r.body.txid}`);
}
const ls = lifeLedger.addressStats(one);
console.log(`  this address: ${ls.claims} claims, ${ls.lifetimeBch} BCH of ${ls.lifetimeCapBch} cap`);
console.log(`  lifetime cap held  ${ls.lifetimeBch <= LIFETIME + 1e-9 ? 'YES' : 'NO — CAP FAILED'}`);

// Many fresh addresses with no daily ceiling: the lifetime cap alone must
// still bound a single address, though it cannot bound the pot (that is the
// daily ceiling's job, proven above).
console.log('\n=== 6 more fresh addresses, daily ceiling still off ===');
for (let i = 200; i < 206; i++) {
  const r = await claim2(mintAddr(i));
  console.log(`  addr#${i}  ${r.status === 200 ? 'PAID ' : 'BLOCK'}  ${r.status}  ${r.body.error || r.body.txid}`);
}
console.log('  (all pay: per-address caps cannot bound the shared pot — that is why');
console.log('   the daily ceiling exists, and it held above)');

app2.server.closeAllConnections?.();
app2.server.close();

console.log('\n=== money ===');
const s = ledger.stats();
console.log(`  ledger claims        ${s.claims}`);
console.log(`  claimed today        ${s.claimedTodayBch} BCH  (ceiling ${s.dailyCeilingBch})`);
console.log(`  daily remaining      ${s.dailyRemainingBch} BCH`);
console.log(`  ceiling held         ${s.claimedTodayBch <= DAILY + 1e-9 ? 'YES' : 'NO — BUDGET FAILED'}`);

console.log('\n=== /api/status as a client sees it ===');
const st = await (await fetch(`${base}/api/status`)).json();
console.log('  ' + JSON.stringify(st).slice(0, 400));

const jl = (await readFile(cfg.ledgerPath, 'utf8')).trim().split('\n').filter(Boolean);
console.log(`\n=== journal: ${jl.length} records written ===`);

server.closeAllConnections?.();
server.close();
await fake.close();
await rm(dir, { recursive: true, force: true });
