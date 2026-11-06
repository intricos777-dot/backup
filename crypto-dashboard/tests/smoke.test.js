// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { test } from 'node:test';
import assert from 'node:assert';
import { existsSync } from 'node:fs';

test('crypto-dashboard has COPYRIGHT.txt', () => {
  assert.strictEqual(existsSync('$HOME/Projects/crypto-dashboard/COPYRIGHT.txt'), true);
});

test('crypto-dashboard has bde-policy.json', () => {
  assert.strictEqual(existsSync('$HOME/Projects/crypto-dashboard/configs/bde-policy.json'), true);
});

test('crypto-dashboard has scripts dir with wrappers', () => {
  const fs = await import('node:fs');
  const scripts = fs.readdirSync('$HOME/Projects/crypto-dashboard/scripts');
  assert.ok(scripts.includes('self-heal.sh'), 'missing self-heal');
  assert.ok(scripts.includes('self-debug.sh'), 'missing self-debug');
  assert.ok(scripts.includes('bde-patrol.sh'), 'missing bde-patrol');
});
