// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

import { Ledger } from '../src/ledger.js';

async function tmpLedger(opts) {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-ledger-'));
  const l = await new Ledger(join(dir, 'claims.jsonl'), opts).load();
  return { l, dir, cleanup: () => rm(dir, { recursive: true, force: true }) };
}

test('first claim for an address is allowed', async () => {
  const { l, cleanup } = await tmpLedger();
  assert.deepEqual(l.checkCooldown('addr1'), { ok: true });
  await cleanup();
});

test('claim is blocked during the cooldown and carries nextClaimAt', async () => {
  const { l, cleanup } = await tmpLedger({ claimIntervalMs: 60_000 });
  l.recordClaim('addr1', 0.0001, 'tx1');
  const r = l.checkCooldown('addr1');
  assert.equal(r.ok, false);
  assert.equal(r.reason, 'cooldown');
  assert.ok(r.nextClaimAt > Date.now());
  await cleanup();
});

test('cooldown expires and the address can claim again', async () => {
  const { l, cleanup } = await tmpLedger({ claimIntervalMs: 60_000 });
  l.recordClaim('addr1', 0.0001, 'tx1');
  assert.equal(l.checkCooldown('addr1').ok, false);
  // Age the claim past the interval rather than sleeping through it.
  l.index.get('addr1').lastClaimMs = Date.now() - 61_000;
  const r = l.checkCooldown('addr1');
  assert.equal(r.ok, true);
  await cleanup();
});

test('one address cannot drain another address cooldown', async () => {
  const { l, cleanup } = await tmpLedger({ claimIntervalMs: 60_000 });
  l.recordClaim('addr1', 0.0001, 'tx1');
  assert.equal(l.checkCooldown('addr2').ok, true);
  await cleanup();
});

test('totals accumulate across claims and sweeps', async () => {
  const { l, cleanup } = await tmpLedger();
  l.recordClaim('addr1', 0.001, 'tx1');
  l.recordClaim('addr2', 0.002, 'tx2');
  l.recordSweep(0.5, 120, 'tx3');
  const s = l.stats();
  assert.equal(s.claims, 2);
  assert.equal(s.claimedBch, 0.003);
  assert.equal(s.sweptBch, 0.5);
  assert.equal(s.addresses, 2);
  await cleanup();
});

test('state survives a reload from the journal', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-ledger-'));
  const path = join(dir, 'claims.jsonl');
  const a = await new Ledger(path, { claimIntervalMs: 60_000 }).load();
  a.recordClaim('addr1', 0.001, 'tx1');
  a.recordClaim('addr1', 0.001, 'tx2');
  a.recordSweep(0.25, 50, 'tx3');
  a.markBoot();

  const b = await new Ledger(path, { claimIntervalMs: 60_000 }).load();
  assert.equal(b.stats().claims, 2);
  assert.equal(b.stats().claimedBch, 0.002);
  assert.equal(b.stats().sweptBch, 0.25);
  assert.equal(b.addressStats('addr1').claims, 2);
  assert.equal(b.checkCooldown('addr1').ok, false);
  await rm(dir, { recursive: true, force: true });
});

test('corrupt journal lines are skipped, not fatal', async () => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-ledger-'));
  const path = join(dir, 'claims.jsonl');
  const { appendFileSync, writeFileSync } = await import('node:fs');
  writeFileSync(path, '');
  appendFileSync(path, 'not json\n');
  appendFileSync(path, JSON.stringify({ t: 'claim', addr: 'a', amount: 0.1, at: Date.now() }) + '\n');
  appendFileSync(path, '\n');
  appendFileSync(path, '{"t":"unknown"}\n');
  const l = await new Ledger(path).load();
  assert.equal(l.stats().claims, 1);
  await rm(dir, { recursive: true, force: true });
});

test('journal is written with owner-only permissions', async () => {
  const { l, cleanup } = await tmpLedger();
  l.recordClaim('addr1', 0.001, 'tx1');
  const { statSync } = await import('node:fs');
  const mode = statSync(l.path).mode & 0o777;
  assert.equal(mode, 0o600);
  await cleanup();
});
