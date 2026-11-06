// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { decodeCashAddr, isValidBchAddress, base58Encode } from '../src/cashaddr.js';

// Real mainnet vectors from the cashaddr spec.
const VALID = [
  'bitcoincash:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6a',
  'bitcoincash:qr95sy3j9xwd2ap32xkykttr4cvcu7as4y0qverfuy',
  '1BpEi6DfDAUFd7GtittLSdBeYJvcoaVggu',
  '1KXrWXciRDZUpQwQmuM1DbwsKDLYAYsVLR',
];

const INVALID = [
  ['bitcoincash:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6b', 'bad checksum'],
  ['bitcoincash:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx', 'truncated'],
  ['bitcoincash:qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq', 'bad checksum 2'],
  ['bitcoincash:0pm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6a', 'charset o/i/l'],
  ['notacashaddr', 'no prefix'],
  ['bitcoincash:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6A', 'mixed case'],
  ['bitcoin:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6a', 'btc prefix'],
  ['', 'empty'],
  ['1', 'too short'],
];

test('accepts valid cashaddr and legacy base58 addresses', () => {
  for (const a of VALID) {
    assert.equal(isValidBchAddress(a), true, `expected valid: ${a}`);
  }
});

test('rejects invalid addresses with a reason', () => {
  for (const [a, why] of INVALID) {
    assert.equal(isValidBchAddress(a), false, `expected invalid (${why}): ${a}`);
  }
});

test('decode reports type and hash for a known P2PKH vector', () => {
  const d = decodeCashAddr('bitcoincash:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6a');
  assert.equal(d.valid, true);
  assert.equal(d.type, 'p2pkh');
  assert.equal(d.hash.length, 20);
  // The legacy form is the same 20-byte hash in base58 with a leading '1'.
  assert.equal(d.legacy[0], '1');
  assert.equal(base58Encode(d.hash).length, d.legacy.length - 1);
});

test('rejects a single-character mutation of a valid address', () => {
  const good = 'bitcoincash:qpm2qsznhks23z7629mms6s4cwef74vcwvy22gdx6a';
  for (let i = 'bitcoincash:'.length; i < good.length; i++) {
    for (const ch of 'qpzry9x8gf2tvdw0s3jn54khce6mua7l') {
      if (good[i] === ch) continue;
      const mutant = good.slice(0, i) + ch + good.slice(i + 1);
      assert.equal(isValidBchAddress(mutant), false, `mutant at ${i} (${ch}) should fail`);
    }
  }
});

test('tolerates all-uppercase cashaddr', () => {
  const a = 'BITCOINCASH:QPM2QSZNHKS23Z7629MMS6S4CWEF74VCWVY22GDX6A';
  assert.equal(isValidBchAddress(a), true);
});
