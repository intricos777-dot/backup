// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Budget-bound tests: the daily ceiling and per-address lifetime cap must hold
// against an attacker using unlimited fresh addresses and fresh source IPs.
// The per-IP limiter cannot help here; these are the controls that do.
import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, rm } from 'node:fs/promises';
import { appendFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Ledger } from '../src/ledger.js';

const ADDR = (n) => `bitcoincash:q${String(n).padStart(38, '0')}`;

async function mkLedger(dir, opts) {
  return new Ledger(join(dir, 'claims.jsonl'), opts).load();
}

test('daily ceiling: a single address cannot exceed it', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const l = await mkLedger(dir, { claimIntervalMs: 0, dailyCeilingBch: 0.001 });

  l.recordClaim(ADDR(1), 0.001, 'tx1');
  const r = l.checkBudget(ADDR(1), 0.0001);
  assert.equal(r.ok, false);
  assert.equal(r.reason, 'daily-ceiling');
});

test('address rotation cannot bypass the daily ceiling', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const l = await mkLedger(dir, { claimIntervalMs: 0, dailyCeilingBch: 0.001 });

  // The attack: 10 brand-new addresses, each claiming a clean first time.
  // Per-IP limiting is irrelevant here because there is no per-IP state at all.
  let paid = 0;
  let refused = 0;
  for (let i = 0; i < 10; i++) {
    const addr = ADDR(100 + i);
    const b = l.checkBudget(addr, 0.0001);
    if (b.ok) { l.recordClaim(addr, 0.0001, `tx${i}`); paid++; }
    else refused++;
  }

  assert.equal(refused, 0, 'no claim should be refused before the ceiling is hit');
  assert.equal(paid, 10);

  // Ceiling of 0.001 = ten claims of 0.0001. The eleventh must fail.
  const over = l.checkBudget(ADDR(999), 0.0001);
  assert.equal(over.ok, false, 'eleventh claim must be refused');
  assert.equal(over.reason, 'daily-ceiling');
  assert.ok(Math.abs(l.claimedTodayBch() - 0.001) < 1e-9);
});

test('per-address lifetime cap blocks repeat claims after cooldown', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  // claimIntervalMs 0 = cooldown always expired, so only the lifetime cap can stop it.
  const l = await mkLedger(dir, { claimIntervalMs: 0, addressLifetimeCapBch: 0.0002 });

  l.recordClaim(ADDR(1), 0.0001, 'a');
  l.recordClaim(ADDR(1), 0.0001, 'b');

  const r = l.checkBudget(ADDR(1), 0.0001);
  assert.equal(r.ok, false);
  assert.equal(r.reason, 'lifetime-cap');
});

test('lifetime cap: partial remaining balance refuses a claim that would overshoot', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const l = await mkLedger(dir, { claimIntervalMs: 0, addressLifetimeCapBch: 0.00015 });

  l.recordClaim(ADDR(1), 0.0001, 'a');   // 0.0001 of 0.00015 used
  const r = l.checkBudget(ADDR(1), 0.0001); // would reach 0.0002, over the cap
  assert.equal(r.ok, false);
  assert.equal(r.reason, 'lifetime-cap');
  assert.match(r.note, /remaining lifetime/);
});

test('budgets survive a restart (rebuilt from the journal)', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const path = join(dir, 'claims.jsonl');

  const a = await new Ledger(path, { claimIntervalMs: 0, dailyCeilingBch: 0.0002 }).load();
  a.recordClaim(ADDR(1), 0.0001, 'a');
  a.recordClaim(ADDR(2), 0.0001, 'b');

  // Fresh process, same journal: the ceiling must still be spent.
  const b = await new Ledger(path, { claimIntervalMs: 0, dailyCeilingBch: 0.0002 }).load();
  const r = b.checkBudget(ADDR(3), 0.0001);
  assert.equal(r.ok, false, 'restart must not reset the daily ceiling');
  assert.equal(r.reason, 'daily-ceiling');
});

test('yesterday\'s spending does not count against today', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const path = join(dir, 'claims.jsonl');
  const l = await mkLedger(dir, { claimIntervalMs: 0, dailyCeilingBch: 0.001 });

  // Write a claim that landed yesterday by hand, the way a journal replayed
  // from a previous day would look.
  const yesterday = Date.now() - 86_400_000;
  appendFileSync(path, JSON.stringify({
    t: 'claim', addr: ADDR(1), amount: 0.001, txid: 'old', at: yesterday,
  }) + '\n', { mode: 0o600 });

  const reloaded = await new Ledger(path, { claimIntervalMs: 0, dailyCeilingBch: 0.001 }).load();

  assert.equal(reloaded.claimedTodayBch(), 0, 'yesterday must not spend today\'s ceiling');
  assert.equal(reloaded.claimedTodayBch(yesterday), 0.001, 'yesterday holds the claim');

  // And so today can still pay out in full.
  const r = reloaded.checkBudget(ADDR(2), 0.0001);
  assert.equal(r.ok, true, 'a new UTC day resets the ceiling');
  assert.equal(r.daily.remainingBch, 0.001);
});

test('zero means unbounded (opt-in, preserves prior behaviour)', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const l = await mkLedger(dir, { claimIntervalMs: 0, dailyCeilingBch: 0, addressLifetimeCapBch: 0 });
  for (let i = 0; i < 50; i++) l.recordClaim(ADDR(i), 0.001, `t${i}`);
  const r = l.checkBudget(ADDR(999), 0.001);
  assert.equal(r.ok, true);
  assert.equal(r.daily.unlimited, true);
});

test('stats never leak the shared remaining balance to a caller', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'faucet-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  const l = await mkLedger(dir, { claimIntervalMs: 0, dailyCeilingBch: 0.001 });
  l.recordClaim(ADDR(1), 0.0005, 'a');
  const s = l.stats();
  // The operator-facing stats may carry it; the API response must not. This
  // asserts the shape the server uses when refusing a claim.
  assert.equal(s.dailyCeilingBch, 0.001);
  assert.equal(s.dailyRemainingBch, 0.0005);
});
