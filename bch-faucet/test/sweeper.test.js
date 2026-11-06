// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Sweeper safety tests. The default config must NEVER broadcast.

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

import { Sweeper } from '../src/sweeper.js';
import { Ledger } from '../src/ledger.js';
import { BchNode } from '../src/rpc.js';
import { encodeCashAddr } from '../src/cashaddr.js';
import { FakeBchNode } from './fake-node.js';
import { mintAddr, quietLog } from './helpers.js';

const DEST = mintAddr(9);

async function setup(cfgOver = {}, balance = 1) {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-sweep-'));
  const fake = await new FakeBchNode({ balance }).listen();
  const node = new BchNode({ url: fake.url, user: 'bch', password: 'x' });
  const ledger = await new Ledger(join(dir, 'c.jsonl')).load();
  const cfg = {
    sweepEnabled: false,
    sweepDestination: '',
    sweepThresholdBch: 0.01,
    walletAccount: '*',
    ...cfgOver,
  };
  const sweeper = new Sweeper({ cfg, ledger, node, log: quietLog });
  return { sweeper, fake, ledger, dir, cleanup: async () => {
    await fake.close();
    await rm(dir, { recursive: true, force: true });
  } };
}

test('disabled by default: maybeSweep is a no-op and sends nothing', async () => {
  const { sweeper, fake, cleanup } = await setup();
  assert.equal(sweeper.enabled, false);
  const r = await sweeper.maybeSweep();
  assert.deepEqual(r, { skipped: 'disabled' });
  assert.equal(fake.sent.length, 0);
  await cleanup();
});

test('enabled but under threshold: no send', async () => {
  const { sweeper, fake, cleanup } = await setup(
    { sweepEnabled: true, sweepDestination: DEST }, 0.005
  );
  const r = await sweeper.sweep();
  assert.equal(r.skipped, 'below-threshold');
  assert.equal(fake.sent.length, 0);
  await cleanup();
});

test('dryRun computes the amount but broadcasts nothing', async () => {
  const { sweeper, fake, cleanup } = await setup(
    { sweepEnabled: true, sweepDestination: DEST }, 1
  );
  const r = await sweeper.sweep({ dryRun: true });
  assert.equal(r.dryRun, true);
  assert.ok(r.amount > 0);
  assert.equal(r.dest, DEST);
  assert.equal(fake.sent.length, 0, 'dry run must not broadcast');
  await cleanup();
});

test('an invalid destination is refused even when sweep is enabled', async () => {
  const { sweeper, fake, cleanup } = await setup(
    { sweepEnabled: true, sweepDestination: 'not-an-address' }, 1
  );
  await assert.rejects(() => sweeper.sweep({ dryRun: false }), /not a valid BCH address/);
  assert.equal(fake.sent.length, 0);
  await cleanup();
});

test('excess above threshold is reserved, not swept', async () => {
  const { sweeper, fake, cleanup } = await setup(
    { sweepEnabled: true, sweepDestination: DEST, sweepThresholdBch: 0.5 }, 0.4
  );
  const r = await sweeper.sweep();
  assert.equal(r.skipped, 'below-threshold');
  assert.equal(fake.sent.length, 0);
  await cleanup();
});

test('a real sweep sends balance minus threshold minus fee, and records it', async () => {
  const { sweeper, fake, ledger, cleanup } = await setup(
    { sweepEnabled: true, sweepDestination: DEST, sweepThresholdBch: 0.01 }, 1
  );
  const r = await sweeper.sweep({ dryRun: false });
  assert.match(r.txid, /^[0-9a-f]{64}$/);
  assert.equal(fake.sent.length, 1);
  assert.equal(fake.sent[0].address, DEST);
  // 1 - 0.01 reserve - 0.0001 fee
  assert.equal(fake.sent[0].amount, 0.9899);
  assert.equal(ledger.stats().sweptBch, 0.9899);
  await cleanup();
});

test('maybeSweep throttles repeat runs', async () => {
  const { sweeper, cleanup } = await setup(
    { sweepEnabled: true, sweepDestination: DEST }, 1
  );
  // Force one real run, then an immediate unforced run must throttle.
  await sweeper.sweep({ dryRun: true });
  sweeper.lastRunMs = Date.now();
  const r = await sweeper.maybeSweep();
  assert.deepEqual(r, { skipped: 'throttled' });
  await cleanup();
});
