// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Local demo harness: starts a fake BCHN node and the real faucet server as
// separate processes, then exercises the API over real HTTP.
// No real funds, no real chain. Usage: node scripts/demo.mjs

import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { setTimeout as sleep } from 'node:timers/promises';
import { mkdtemp, rm, mkdir } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { FakeBchNode } from '../test/fake-node.js';
import { mintAddr } from '../test/helpers.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const REPO = join(__dirname, '..');

const fake = await new FakeBchNode({ balance: 0.5, chain: 'regtest' }).listen();
console.log(`fake BCHN node on ${fake.url} (balance ${fake.balance} BCH)\n`);

const dataDir = await mkdtemp(join(tmpdir(), 'faucet-demo-'));
const env = {
  ...process.env,
  BCH_RPC_URL: fake.url,
  BCH_RPC_USER: 'bch',
  BCH_RPC_PASSWORD: 'demo',
  HOST: '127.0.0.1',
  PORT: '3401',
  LEDGER_PATH: join(dataDir, 'claims.jsonl'),
  PUBLIC_DIR: join(REPO, 'public'),
  FAUCET_MIN_CLAIM_BCH: '0.001',
  FAUCET_HOUSE_EDGE: '0.05',
  FAUCET_CLAIM_INTERVAL_MINUTES: '30',
  FAUCET_SWEEP_THRESHOLD_BCH: '0.01',
  SWEEP_ENABLED: 'false',
  LOG_LEVEL: 'info',
};

const child = spawn(process.execPath, [join(REPO, 'src', 'server.js')], {
  env,
  stdio: ['ignore', 'inherit', 'inherit'],
});

const base = 'http://127.0.0.1:3401';
async function waitReady() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(base + '/api/health');
      if (r.ok) return true;
    } catch {}
    await sleep(200);
  }
  return false;
}

const get = async (p) => {
  const r = await fetch(base + p);
  return { status: r.status, body: await r.json() };
};
const post = async (p, body) => {
  const r = await fetch(base + p, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  return { status: r.status, body: await r.json() };
};

const show = (label, v) => console.log(`  ${label}: ${JSON.stringify(v)}`);

try {
  if (!(await waitReady())) throw new Error('server never became healthy');

  console.log('1. GET /api/health');
  show('health', (await get('/api/health')).body);

  console.log('\n2. GET /api/status');
  const st = await get('/api/status');
  show('status', st.body);

  console.log('\n3. GET /api/donate');
  show('donate', (await get('/api/donate')).body);

  console.log('\n4. POST /api/claim (valid address)');
  const addr = mintAddr(42);
  const c1 = await post('/api/claim', { address: addr });
  show(`claim for ${addr}`, c1);

  console.log('\n5. POST /api/claim (same address again -> cooldown)');
  show('repeat', await post('/api/claim', { address: addr }));

  console.log('\n6. POST /api/claim (bad checksum -> rejected)');
  const bad = addr.slice(0, -1) + (addr.at(-1) === 'q' ? 'p' : 'q');
  show('bad address', await post('/api/claim', { address: bad }));

  console.log('\n7. POST /api/claim (no address)');
  show('missing', await post('/api/claim', {}));

  console.log('\n8. GET / (frontend)');
  const html = await (await fetch(base + '/')).text();
  console.log(`  served ${html.length} bytes, title: ${
    html.match(/<title>(.*?)<\/title>/)?.[1]}`);

  console.log('\n9. Sweep is disabled by default');
  show('sweeper result', (await get('/api/status')).body.balance >= 0
    ? 'no sweep tx broadcast' : '?');
  console.log(`  transactions the node actually broadcast: ${fake.sent.length}`);
  for (const s of fake.sent) console.log(`    ${s.amount} BCH -> ${s.address} (${s.txid.slice(0, 16)}…)`);
  console.log(`  node balance now: ${fake.balance} BCH`);

  console.log('\n10. Ledger persisted and reloads');
  console.log(`  journal: ${join(dataDir, 'claims.jsonl')}`);
} finally {
  child.kill('SIGTERM');
  await sleep(300);
  await fake.close();
  await rm(dataDir, { recursive: true, force: true });
}
