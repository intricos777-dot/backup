// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Bitcoin Cash CashAddr validation (BCH only, mainnet + regtest/testnet prefixes).
// Reference: https://github.com/bitcoincashorg/bitcoincash.org/blob/master/spec/cashaddr.md

import { createHash } from 'node:crypto';

const CHARSET = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l';
const GENERATOR = [0x98f2bc8e61, 0x79b76d99e2, 0xf33e5fb3c4, 0xae2eabe2a8, 0x1e4f43e470];

// CashAddr network prefixes. BCH (post-fork) uses one version byte for both
// P2PKH and P2SH; the distinction lives in the version byte's type bits.
const PREFIXES = {
  bitcoincash: { network: 'mainnet', typeBits: 0 },
  bchtest: { network: 'testnet', typeBits: 1 },
  bchreg: { network: 'regtest', typeBits: 1 },
};

function polymod(values) {
  let c = 1n;
  for (const d of values) {
    const c0 = c >> 35n;
    c = ((c & 0x07ffffffffn) << 5n) ^ BigInt(d);
    for (let i = 0; i < 5; i++) {
      if ((c0 >> BigInt(i)) & 1n) c ^= BigInt(GENERATOR[i]);
    }
  }
  return c ^ 1n;
}

function prefixExpand(prefix) {
  const out = [];
  for (const ch of prefix) out.push(ch.charCodeAt(0) & 0x1f);
  out.push(0);
  return out;
}

/** Encode a hash into a CashAddr. Inverse of decodeCashAddr.
 *  @param {Uint8Array} hash
 *  @param {{prefix?: string, type?: 'p2pkh'|'p2sh'}} opts
 */
export function encodeCashAddr(hash, { prefix = 'bitcoincash', type = 'p2pkh' } = {}) {
  // The 3-bit size field encodes 20 + 4k bytes, so 20..48 bytes is the full range.
  if (hash.length < 20 || hash.length > 48) {
    throw new Error('hash must be 20..48 bytes (the CashAddr size field allows only 20 + 4k)');
  }
  if (!PREFIXES[prefix]) throw new Error(`unknown prefix: ${prefix}`);
  const sizeBits = (hash.length * 8 - 160) / 32;
  if (!Number.isInteger(sizeBits)) {
    throw new Error('hash length must be 20 + 4k bytes');
  }
  const typeBits = type === 'p2sh' ? 1 : 0;
  const version = (typeBits << 3) | sizeBits;
  const groups = convertBits([...hash], 8, 5, true);
  // Placeholder zeros for the eight checksum groups, then overwrite in place.
  const payload = [version, ...groups, 0, 0, 0, 0, 0, 0, 0, 0];
  const mod = polymod([...prefixExpand(prefix), ...payload]);
  for (let i = 0; i < 8; i++) {
    payload[payload.length - 8 + i] = Number((mod >> BigInt(5 * (7 - i))) & 31n);
  }
  return prefix + ':' + payload.map((v) => CHARSET[v]).join('');
}

/** Decode 8-to-5 groups into 5-bit words, zero-padding the final partial group. */
function convertBits(data, from, to, pad) {
  let acc = 0;
  let bits = 0;
  const out = [];
  const maxv = (1 << to) - 1;
  for (const value of data) {
    if (value < 0 || value >> from !== 0) throw new Error('invalid value in convertBits');
    acc = (acc << from) | value;
    bits += from;
    while (bits >= to) {
      bits -= to;
      out.push((acc >> bits) & maxv);
    }
  }
  if (pad) {
    if (bits > 0) out.push((acc << (to - bits)) & maxv);
  } else if (bits >= from || ((acc << (to - bits)) & maxv) !== 0) {
    throw new Error('invalid padding in convertBits');
  }
  return out;
}

/**
 * Validate a CashAddr.
 * @returns {{valid: boolean, prefix?: string, type?: 'p2pkh'|'p2sh', hash?: Uint8Array, legacy?: string, reason?: string}}
 */
export function decodeCashAddr(addr) {
  if (typeof addr !== 'string' || addr.length < 8 || addr.length > 100) {
    return { valid: false, reason: 'length' };
  }
  // The spec tolerates all-upper or all-lower, but never mixed case.
  // Legacy base58 addresses are case-SENSITIVE and must be left alone.
  const hasLower = addr !== addr.toUpperCase();
  const hasUpper = addr !== addr.toLowerCase();
  if (hasLower && hasUpper) return { valid: false, reason: 'mixed-case' };
  const lower = addr.toLowerCase();

  const sep = lower.lastIndexOf(':');
  if (sep < 1) return { valid: false, reason: 'no-prefix' };
  const prefix = lower.slice(0, sep);
  const payload = lower.slice(sep + 1);

  const cfg = PREFIXES[prefix];
  if (!cfg) return { valid: false, reason: 'unknown-prefix' };
  if (!/^[qpzry9x8gf2tvdw0s3jn54khce6mua7l]+$/.test(payload)) {
    return { valid: false, reason: 'bad-charset' };
  }

  const values = [];
  for (const ch of payload) values.push(CHARSET.indexOf(ch));

  // Version byte encodes type in bit 3..2 and size in bit 1..0.
  if (values.length < 8) return { valid: false, reason: 'too-short' };
  const version = values[0];
  if (version & 0x80) return { valid: false, reason: 'reserved-bit' };
  const typeBits = (version >> 3) & 0x1f;
  // hashBits = 160 + sizeBits*32  (20-byte base, 4-byte increments per spec)
  const hashBits = 160 + (version & 0x07) * 32;
  if (typeBits !== 0 && typeBits !== 1) return { valid: false, reason: 'reserved-type' };
  if (hashBits < 160 || hashBits > 520) return { valid: false, reason: 'bad-hash-size' };

  // The payload after the version byte is hash groups followed by 8 checksum
  // groups. Convert only the hash groups: the trailing 5-bit checksum groups
  // would leave a non-zero 5-bit remainder and are not valid 8-bit padding.
  // A hash of H bits occupies ceil(H/5) 5-bit groups; the final group is
  // zero-padded. Only those groups are converted back to bytes — the eight
  // checksum groups must be excluded or the bit-packer sees invalid padding.
  const hashGroups = Math.ceil(hashBits / 5);
  if (values.length - 1 < hashGroups + 8) return { valid: false, reason: 'too-short' };
  const data = convertBits(values.slice(1, 1 + hashGroups), 5, 8, false);
  if (polymod([...prefixExpand(prefix), ...values]) !== 0n) {
    return { valid: false, reason: 'checksum' };
  }

  const type = typeBits === 0 ? 'p2pkh' : 'p2sh';
  const hash = Uint8Array.from(data);

  // Legacy form: payload with no type distinction, version bits all zero.
  let legacy = null;
  if (hashBits === 160) {
    legacy = '1' + base58Encode(hash);
  }
  return { valid: true, prefix, type, hash, legacy };
}

const B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz';

export function base58Encode(bytes) {
  let num = 0n;
  for (const b of bytes) num = (num << 8n) | BigInt(b);
  let out = '';
  while (num > 0n) {
    out = B58[Number(num % 58n)] + out;
    num /= 58n;
  }
  for (const b of bytes) {
    if (b !== 0) break;
    out = '1' + out;
  }
  return out;
}

export function isValidBchAddress(addr) {
  if (typeof addr !== 'string') return false;
  const t = addr.trim();
  if (t.includes(':')) return decodeCashAddr(t).valid;
  // Legacy base58 mainnet P2PKH/P2SH.
  if (!/^[13][a-km-zA-HJ-NP-Z1-9]{25,34}$/.test(t)) return false;
  return base58CheckDecode(t) !== null;
}

export function base58CheckDecode(str) {
  let num = 0n;
  for (const ch of str) {
    const i = B58.indexOf(ch);
    if (i < 0) return null;
    num = num * 58n + BigInt(i);
  }
  const bytes = [];
  while (num > 0n) {
    bytes.unshift(Number(num & 0xffn));
    num >>= 8n;
  }
  for (const ch of str) {
    if (ch !== '1') break;
    bytes.unshift(0);
  }
  if (bytes.length < 5) return null;
  const body = Uint8Array.from(bytes.slice(0, -4));
  const given = bytes.slice(-4);
  const chk = checksum4(body);
  for (let i = 0; i < 4; i++) if (chk[i] !== given[i]) return null;
  return body;
}

/** Base58Check = base58(payload || sha256(sha256(payload))[0:4]). */
function checksum4(body) {
  return [...createHash('sha256').update(createHash('sha256').update(body).digest())
    .digest().subarray(0, 4)];
}
