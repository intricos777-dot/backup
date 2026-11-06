// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Claim ledger: per-address cooldown and lifetime counters.
// Durability: append-only JSONL journal + in-memory index rebuilt on boot.

import {
  createReadStream, existsSync, mkdirSync, appendFileSync, readFileSync, writeFileSync, chmodSync,
} from 'node:fs';
import { createInterface } from 'node:readline';
import { dirname, resolve } from 'node:path';

export class Ledger {
  /**
   * @param {string} path  path to the JSONL journal
   * @param {{claimIntervalMs?: number, cooldownBump?: number}} opts
   */
  constructor(path, opts = {}) {
    this.path = resolve(path);
    this.claimIntervalMs = opts.claimIntervalMs ?? 30 * 60 * 1000;
    /**
     * Money bounds. These are the controls that actually cap loss: the
     * per-IP rate limiter is trivially defeated with fresh source addresses,
     * so it bounds a casual abuser, not a determined one. A global daily
     * ceiling and a per-address lifetime cap hold regardless of who is asking
     * or how many addresses they bring.
     */
    this.dailyCeilingBch = opts.dailyCeilingBch ?? 0;
    this.addressLifetimeCapBch = opts.addressLifetimeCapBch ?? 0;
    /** address -> { lastClaimMs, claims, lifetimeBch } */
    this.index = new Map();
    this.totals = { claims: 0, claimedBch: 0, sweptBch: 0, sweptUsd: 0 };
    /** UTC day key (YYYY-MM-DD) -> BCH claimed that day */
    this.daily = new Map();
    this.startedAt = Date.now();
    mkdirSync(dirname(this.path), { recursive: true });
  }

  /** UTC day key. Bucketing on UTC means the ceiling resets at a predictable
   *  instant regardless of the server's local timezone. */
  static _dayKey(ms) {
    return new Date(ms).toISOString().slice(0, 10);
  }

  async load() {
    if (!existsSync(this.path)) {
      // Create owner-only up front: the journal records claim history.
      writeFileSync(this.path, '', { flag: 'a', mode: 0o600 });
      chmodSync(this.path, 0o600);
      return this;
    }
    const rl = createInterface({
      input: createReadStream(this.path, 'utf8'),
      crlfDelay: Infinity,
    });
    for await (const line of rl) {
      const s = line.trim();
      if (!s) continue;
      let rec;
      try { rec = JSON.parse(s); } catch { continue; }
      this._apply(rec);
    }
    rl.close();
    return this;
  }

  _apply(rec) {
    switch (rec.t) {
      case 'claim': {
        const e = this.index.get(rec.addr) ?? { lastClaimMs: 0, claims: 0, lifetimeBch: 0 };
        e.lastClaimMs = Math.max(e.lastClaimMs, rec.at ?? 0);
        e.claims += 1;
        e.lifetimeBch += rec.amount ?? 0;
        this.index.set(rec.addr, e);
        this.totals.claims += 1;
        this.totals.claimedBch += rec.amount ?? 0;
        const day = Ledger._dayKey(rec.at ?? Date.now());
        this.daily.set(day, (this.daily.get(day) ?? 0) + (rec.amount ?? 0));
        break;
      }
      case 'sweep':
        this.totals.sweptBch += rec.amount ?? 0;
        this.totals.sweptUsd += rec.usdValue ?? 0;
        break;
      case 'boot':
        this.startedAt = rec.at ?? this.startedAt;
        break;
      default:
        break;
    }
  }

  _write(rec) {
    appendFileSync(this.path, JSON.stringify(rec) + '\n', { mode: 0o600 });
    this._apply(rec);
  }

  /** @returns {{ok:true}|{ok:false, reason:string, nextClaimAt:number}} */
  checkCooldown(address) {
    const e = this.index.get(address);
    if (!e || !e.lastClaimMs) return { ok: true };
    const next = e.lastClaimMs + this.claimIntervalMs;
    if (Date.now() >= next) return { ok: true };
    return { ok: false, reason: 'cooldown', nextClaimAt: next };
  }

  /** BCH already claimed today (UTC), across every address. */
  claimedTodayBch(now = Date.now()) {
    return this.daily.get(Ledger._dayKey(now)) ?? 0;
  }

  /**
   * The global money bound. Holds no matter how many addresses or source IPs
   * the caller brings, which is the property the per-IP limiter lacks.
   * A 0 ceiling means "no limit configured" (opt-in, preserves old behaviour).
   */
  checkDailyCeiling(now = Date.now()) {
    if (!(this.dailyCeilingBch > 0)) return { ok: true, unlimited: true };
    const spent = this.claimedTodayBch(now);
    if (spent >= this.dailyCeilingBch) {
      return { ok: false, reason: 'daily-ceiling', spentBch: spent, ceilingBch: this.dailyCeilingBch };
    }
    return { ok: true, remainingBch: Number((this.dailyCeilingBch - spent).toFixed(8)) };
  }

  /**
   * Per-address lifetime bound. Makes address rotation non-free: a caller who
   * generates fresh addresses still cannot draw more than the cap in total.
   */
  checkAddressLifetime(address, now = Date.now()) {
    if (!(this.addressLifetimeCapBch > 0)) return { ok: true, unlimited: true };
    const got = this.index.get(address)?.lifetimeBch ?? 0;
    if (got >= this.addressLifetimeCapBch) {
      return { ok: false, reason: 'lifetime-cap', lifetimeBch: got, capBch: this.addressLifetimeCapBch };
    }
    return { ok: true, remainingBch: Number((this.addressLifetimeCapBch - got).toFixed(8)) };
  }

  /** Both money bounds at once, for a claim of `amountBch`. */
  checkBudget(address, amountBch, now = Date.now()) {
    const day = this.checkDailyCeiling(now);
    if (!day.ok) return day;
    const life = this.checkAddressLifetime(address, now);
    if (!life.ok) return life;
    if (!day.unlimited && day.remainingBch < amountBch) {
      return { ok: false, reason: 'daily-ceiling', spentBch: this.claimedTodayBch(now),
               ceilingBch: this.dailyCeilingBch, note: 'remaining balance below claim size' };
    }
    if (!life.unlimited && life.remainingBch < amountBch) {
      return { ok: false, reason: 'lifetime-cap',
               lifetimeBch: this.index.get(address)?.lifetimeBch ?? 0,
               capBch: this.addressLifetimeCapBch, note: 'remaining lifetime below claim size' };
    }
    return { ok: true, daily: day, lifetime: life };
  }

  recordClaim(address, amountBch, txid) {
    this._write({ t: 'claim', addr: address, amount: amountBch, txid, at: Date.now() });
  }

  recordSweep(amountBch, usdValue, txid) {
    this._write({ t: 'sweep', amount: amountBch, usd: usdValue, txid, at: Date.now() });
  }

  markBoot() {
    this._write({ t: 'boot', at: Date.now() });
  }

  stats() {
    const day = Ledger._dayKey(Date.now());
    return {
      ...this.totals,
      addresses: this.index.size,
      claimedTodayBch: Number((this.daily.get(day) ?? 0).toFixed(8)),
      dailyCeilingBch: this.dailyCeilingBch || null,
      dailyRemainingBch: this.dailyCeilingBch
        ? Number(Math.max(0, this.dailyCeilingBch - (this.daily.get(day) ?? 0)).toFixed(8))
        : null,
    };
  }

  /** Snapshot for a single address. */
  addressStats(address) {
    const e = this.index.get(address);
    const lifetimeBch = e?.lifetimeBch ?? 0;
    return {
      claims: e?.claims ?? 0,
      lifetimeBch: Number(lifetimeBch.toFixed(8)),
      lifetimeCapBch: this.addressLifetimeCapBch || null,
      lifetimeRemainingBch: this.addressLifetimeCapBch
        ? Number(Math.max(0, this.addressLifetimeCapBch - lifetimeBch).toFixed(8))
        : null,
      lastClaimMs: e?.lastClaimMs ?? 0,
      nextClaimAt: e?.lastClaimMs ? e.lastClaimMs + this.claimIntervalMs : 0,
    };
  }
}
