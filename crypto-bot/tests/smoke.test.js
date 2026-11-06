// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { test } from 'node:test';
import assert from 'node:assert';
import { existsSync, readdirSync } from 'node:fs';
import os from 'node:os';

const ROOT = os.homedir() + '/Projects/crypto-bot';

test('crypto-bot has COPYRIGHT.txt', () => {
  assert.strictEqual(existsSync(ROOT + '/COPYRIGHT.txt'), true);
});

test('crypto-bot has bde-policy.json', () => {
  assert.strictEqual(existsSync(ROOT + '/configs/bde-policy.json'), true);
});

test('crypto-bot has scripts dir with wrappers', () => {
  const scripts = readdirSync(ROOT + '/scripts');
  assert.ok(scripts.includes('self-heal.sh'), 'missing self-heal');
  assert.ok(scripts.includes('self-debug.sh'), 'missing self-debug');
  assert.ok(scripts.includes('bde-patrol.sh'), 'missing bde-patrol');
});
