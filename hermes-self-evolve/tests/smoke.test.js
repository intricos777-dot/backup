// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { test } from 'node:test';
import assert from 'node:assert';
import { existsSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

const REPO = join(homedir(), 'Projects/hermes-self-evolve');

test('repo has COPYRIGHT.txt', () => {
  assert.strictEqual(existsSync(join(REPO, 'COPYRIGHT.txt')), true);
});

test('repo has bde-policy.json', () => {
  assert.strictEqual(existsSync(join(REPO, 'configs/bde-policy.json')), true);
});

test('repo has scripts dir with wrappers', () => {
  const scripts = readdirSync(join(REPO, 'scripts'));
  assert.ok(scripts.includes('self-heal-evolve.sh'), 'missing self-heal');
  assert.ok(scripts.includes('debug-evolve.sh'), 'missing debug');
  assert.ok(scripts.includes('bde-evolve-patrol.sh'), 'missing bde patrol');
});