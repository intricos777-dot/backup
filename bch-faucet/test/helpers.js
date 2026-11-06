// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Test helpers: mint real, checksum-valid CashAddr addresses.
// Never hand-write a CashAddr in a test — the checksum is easy to get wrong
// and a bad fixture looks like a validator bug.

import { encodeCashAddr } from '../src/cashaddr.js';

export function mintAddr(seed, opts = {}) {
  const h = Uint8Array.from({ length: 20 }, (_, i) => (seed * 31 + i * 17 + 7) & 0xff);
  return encodeCashAddr(h, opts);
}

export const quietLog = { error() {}, warn() {}, info() {}, debug() {} };
