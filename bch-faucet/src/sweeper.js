// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Sweep: when the hot wallet balance exceeds SWEEP_THRESHOLD_BCH, move the
// excess to SWEEP_DESTINATION (a Coinbase deposit address, per the frontend).
//
// MONEY SAFETY: sweeping moves real funds. It is OFF unless SWEEP_ENABLED=true
// and SWEEP_DESTINATION is a valid BCH address. Fee estimation is read-only;
// the actual send is a single sendtoaddress call.

import { isValidBchAddress } from './cashaddr.js';

export class Sweeper {
  constructor({ cfg, ledger, node, log }) {
    this.cfg = cfg;
    this.ledger = ledger;
    this.node = node;
    this.log = log;
    this.running = false;
    this.lastRunMs = 0;
    this.lastResult = null;
  }

  get enabled() {
    return Boolean(this.cfg.sweepEnabled && this.cfg.sweepDestination);
  }

  /** Fire-and-forget after a claim. */
  async maybeSweep(force = false) {
    if (!this.enabled) return { skipped: 'disabled' };
    if (this.running) return { skipped: 'busy' };
    const cooldown = 5 * 60_000;
    if (!force && Date.now() - this.lastRunMs < cooldown) {
      return { skipped: 'throttled' };
    }
    this.running = true;
    this.lastRunMs = Date.now();
    try {
      return await this.sweep();
    } finally {
      this.running = false;
    }
  }

  /**
   * Compute and (when enabled) execute a sweep. `dryRun` never broadcasts.
   */
  async sweep({ dryRun = true } = {}) {
    const dest = this.cfg.sweepDestination;
    if (!isValidBchAddress(dest)) {
      throw new Error('SWEEP_DESTINATION is not a valid BCH address — refusing to sweep');
    }
    const balance = Number(await this.node.getBalance(this.cfg.walletAccount, 0));
    const reserve = this.cfg.sweepThresholdBch;
    const excess = balance - reserve;
    if (excess <= 0) {
      this.lastResult = { at: Date.now(), skipped: 'below-threshold', balance, reserve };
      return this.lastResult;
    }

    // Estimate the fee for a single-output send so we do not overshoot.
    let fee = 0.0001;
    let est = null;
    try {
      est = await this.node.call('estimatesmartfee', [1]);
      if (est && est.feerate) fee = Math.max(fee, est.feerate);
    } catch {
      // Keep the conservative floor.
    }
    const amount = Number((excess - fee).toFixed(8));
    if (amount <= 0) {
      this.lastResult = { at: Date.now(), skipped: 'below-fee', balance, excess, fee };
      return this.lastResult;
    }

    if (dryRun) {
      this.lastResult = { at: Date.now(), dryRun: true, balance, excess, fee, amount, dest };
      this.log.info('sweep dry-run', this.lastResult);
      return this.lastResult;
    }

    const txid = await this.node.sendToAddress(dest, amount);
    this.ledger.recordSweep(amount, 0, txid);
    this.lastResult = { at: Date.now(), txid, amount, dest, balance, excess, fee };
    this.log.info('swept', this.lastResult);
    return this.lastResult;
  }
}
