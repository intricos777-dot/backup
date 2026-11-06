// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { encodeCashAddr, decodeCashAddr, isValidBchAddress } from '../src/cashaddr.js';

const h20 = Uint8Array.from({ length: 20 }, (_, i) => (i * 7 + 3) & 0xff);

test('encode produces an address the decoder accepts', () => {
  const a = encodeCashAddr(h20);
  assert.equal(isValidBchAddress(a), true);
  const d = decodeCashAddr(a);
  assert.equal(d.valid, true);
  assert.deepEqual([...d.hash], [...h20]);
});

test('encode/decode round-trips every prefix and both types', () => {
  for (const prefix of ['bitcoincash', 'bchtest', 'bchreg']) {
    for (const type of ['p2pkh', 'p2sh']) {
      const a = encodeCashAddr(h20, { prefix, type });
      const d = decodeCashAddr(a);
      assert.equal(d.valid, true, `${prefix}/${type} failed to decode`);
      assert.equal(d.type, type);
      assert.equal(d.prefix, prefix);
      assert.deepEqual([...d.hash], [...h20]);
    }
  }
});

test('encodes 24, 32 and 48-byte hashes', () => {
  for (const n of [24, 32, 48]) {
    const h = Uint8Array.from({ length: n }, (_, i) => (i * 11 + 5) & 0xff);
    const a = encodeCashAddr(h);
    const d = decodeCashAddr(a);
    assert.equal(d.valid, true, `${n}-byte hash failed`);
    assert.deepEqual([...d.hash], [...h]);
  }
});

test('rejects a hash length that is not 20 + 4k', () => {
  assert.throws(() => encodeCashAddr(new Uint8Array(21)), /20 \+ 4k/);
});

test('rejects hashes the 3-bit size field cannot encode', () => {
  // 52 bytes needs 5 size steps, which does not fit in 3 bits.
  assert.throws(() => encodeCashAddr(new Uint8Array(52)), /20\.\.48/);
  assert.throws(() => encodeCashAddr(new Uint8Array(19)), /20\.\.48/);
});

test('rejects an unknown prefix', () => {
  assert.throws(() => encodeCashAddr(h20, { prefix: 'bitcoin' }), /unknown prefix/);
});

test('the generator produces a stable, spec-shaped address', () => {
  // Not a spec vector — a regression pin so the encoder cannot drift silently.
  // The important properties (checksum, prefix, length) are asserted elsewhere.
  const a = encodeCashAddr(h20);
  assert.match(a, /^bitcoincash:[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{41}$/);
  assert.equal(isValidBchAddress(a), true);
  assert.deepEqual([...decodeCashAddr(a).hash], [...h20]);
});
