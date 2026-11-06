// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// End-to-end API tests against the fake BCHN node. No real funds, no network.

import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, rm, cp, mkdir } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

import { createApp } from '../src/server.js';
import { Ledger } from '../src/ledger.js';
import { BchNode } from '../src/rpc.js';
import { FakeBchNode } from './fake-node.js';
import { mintAddr, quietLog } from './helpers.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const REPO = join(__dirname, '..');

// Real mainnet vectors from the cashaddr spec, plus minted ones for variety.
const GOOD = 'bitcoincash:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6a';
const GOOD2 = 'bitcoincash:qr95sy3j9xwd2ap32xkykttr4cvcu7as4y0qverfuy';
const GOOD3 = mintAddr(3);

let fake, node, dir, base, ledger, log;

function baseCfg(over = {}) {
  return {
    port: 0, host: '127.0.0.1',
    rpcUrl: '', rpcUser: 'bch', rpcPassword: 'x', walletAccount: '*',
    minClaimBch: 0.001, houseEdge: 0.05, claimIntervalMinutes: 30,
    sweepThresholdBch: 0.01, donationMinimumBch: 0.0001,
    sweepEnabled: false, sweepDestination: '',
    ledgerPath: join(dir, 'claims.jsonl'),
    publicDir: join(REPO, 'public'),
    // Generous: individual tests assert their own throttling with a
    // dedicated server. A low budget here would make unrelated tests 429.
    maxClaimPerHour: 1000, trustProxy: false, logLevel: 'error',
    missing: [], ...over,
  };
}

before(async () => {
  fake = await new FakeBchNode({ balance: 0.5 }).listen();
  node = new BchNode({ url: fake.url, user: 'bch', password: 'x' });
  dir = await mkdtemp(join(tmpdir(), 'faucet-api-'));
  ledger = await new Ledger(join(dir, 'claims.jsonl'), { claimIntervalMs: 30 * 60_000 }).load();

  const { server } = createApp(baseCfg(), { node, ledger, log: quietLog });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  base = `http://127.0.0.1:${server.address().port}`;
  globalThis.__server = server;
});

after(async () => {
  // Node's fetch keeps connections alive; close() would wait for them.
  globalThis.__server?.closeAllConnections?.();
  globalThis.__server?.close();
  await fake.close();
  await rm(dir, { recursive: true, force: true });
});

const post = (path, body) =>
  fetch(base + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });

test('GET /api/status returns every field the frontend renders', async () => {
  const res = await fetch(base + '/api/status');
  assert.equal(res.status, 200);
  const d = await res.json();
  for (const k of [
    'walletAddress', 'balance', 'totalClaimed', 'totalClaims', 'totalSwept',
    'communityFund', 'uptime', 'houseEdge', 'minClaim', 'sweepThreshold',
  ]) {
    assert.ok(k in d, `missing field consumed by index.html: ${k}`);
  }
  assert.equal(typeof d.balance, 'number');
  assert.equal(d.minClaim, 0.001);
  assert.equal(d.houseEdge, 0.05);
});

test('GET /api/donate returns an address and a minimum', async () => {
  const d = await (await fetch(base + '/api/donate')).json();
  assert.equal(typeof d.address, 'string');
  assert.equal(d.minimum, 0.0001);
});

test('POST /api/claim pays net of house edge and returns a txid', async () => {
  const before = fake.balance;
  const res = await post('/api/claim', { address: GOOD });
  assert.equal(res.status, 200);
  const d = await res.json();
  assert.equal(d.success, true);
  assert.equal(d.amount, 0.00095); // 0.001 * (1 - 0.05)
  assert.match(d.txid, /^[0-9a-f]{64}$/);
  assert.equal(fake.balance, Number((before - 0.00095).toFixed(8)));
  // The payout went to the address the caller asked for.
  assert.equal(fake.sent.at(-1).address, GOOD);
});

test('cooldown blocks a repeat claim and reports nextClaimAt', async () => {
  const res = await post('/api/claim', { address: GOOD });
  assert.equal(res.status, 429);
  const d = await res.json();
  assert.equal(d.success, false);
  assert.ok(d.nextClaimAt > Date.now());
  // No second transaction was broadcast.
  assert.equal(fake.sent.filter((s) => s.address === GOOD).length, 1);
});

test('a different address can still claim', async () => {
  const res = await post('/api/claim', { address: GOOD2 });
  assert.equal(res.status, 200);
  assert.equal((await res.json()).success, true);
});

test('invalid addresses are rejected without touching the wallet', async () => {
  const sentBefore = fake.sent.length;
  for (const bad of [
    'not-an-address',
    'bitcoincash:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6b', // bad checksum
    'bitcoin:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6a',     // wrong prefix
    '',
  ]) {
    const res = await post('/api/claim', { address: bad });
    assert.equal(res.status, 400, `expected 400 for ${JSON.stringify(bad)}`);
    assert.equal((await res.json()).success, false);
  }
  assert.equal(fake.sent.length, sentBefore);
});

test('missing address is a 400', async () => {
  const res = await post('/api/claim', {});
  assert.equal(res.status, 400);
  assert.equal((await res.json()).success, false);
});

test('malformed JSON body is a 400, not a 500', async () => {
  const res = await fetch(base + '/api/claim', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: '{not json',
  });
  assert.equal(res.status, 400);
});

test('an empty wallet returns 503 rather than broadcasting', async () => {
  const d2 = await mkdtemp(join(tmpdir(), 'faucet-dry-'));
  const l2 = await new Ledger(join(d2, 'c.jsonl'), { claimIntervalMs: 60_000 }).load();
  const fake2 = await new FakeBchNode({ balance: 0 }).listen();
  const n2 = new BchNode({ url: fake2.url, user: 'bch', password: 'x' });
  const { server: s2 } = createApp(baseCfg(), { node: n2, ledger: l2, log: quietLog });
  await new Promise((r) => s2.listen(0, '127.0.0.1', r));
  const b2 = `http://127.0.0.1:${s2.address().port}`;

  const res = await fetch(b2 + '/api/claim', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ address: GOOD }),
  });
  assert.equal(res.status, 503);
  assert.equal(fake2.sent.length, 0, 'must not broadcast with an empty wallet');

  s2.closeAllConnections?.();
  await s2.close();
  await fake2.close();
  await rm(d2, { recursive: true, force: true });
});

test('rate limit trips and returns Retry-After', async () => {
  const d3 = await mkdtemp(join(tmpdir(), 'faucet-rl-'));
  const l3 = await new Ledger(join(d3, 'c.jsonl'), { claimIntervalMs: 1 }).load();
  const fake3 = await new FakeBchNode({ balance: 1 }).listen();
  const n3 = new BchNode({ url: fake3.url, user: 'bch', password: 'x' });
  const { server: s3 } = createApp(
    baseCfg({ maxClaimPerHour: 2, claimIntervalMinutes: 0 }),
    { node: n3, ledger: l3, log: quietLog }
  );
  await new Promise((r) => s3.listen(0, '127.0.0.1', r));
  const b3 = `http://127.0.0.1:${s3.address().port}`;
  const claim = (a) => fetch(b3 + '/api/claim', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ address: a }),
  });

  assert.equal((await claim(GOOD)).status, 200);
  assert.equal((await claim(GOOD2)).status, 200);
  const third = await claim(GOOD3);
  assert.equal(third.status, 429);
  assert.ok(third.headers.get('retry-after'));

  s3.closeAllConnections?.();
  await s3.close();
  await fake3.close();
  await rm(d3, { recursive: true, force: true });
});

test('GET /api/health reports RPC reachability', async () => {
  const res = await fetch(base + '/api/health');
  assert.equal(res.status, 200);
  const d = await res.json();
  assert.equal(d.ok, true);
  assert.ok(d.uptime);
});

test('unknown API route is a JSON 404', async () => {
  const res = await fetch(base + '/api/nope');
  assert.equal(res.status, 404);
  assert.equal((await res.json()).success, false);
});

test('static frontend is served at /', async () => {
  const res = await fetch(base + '/');
  assert.equal(res.status, 200);
  const html = await res.text();
  assert.match(html, /Community BCH Faucet/);
});

test('path traversal is refused', async () => {
  const res = await fetch(base + '/../../../../etc/passwd');
  // fetch normalises the path client-side, so assert we never serve /etc/passwd
  const body = await res.text();
  assert.ok(!body.includes('root:'), 'must not leak /etc/passwd');
});
