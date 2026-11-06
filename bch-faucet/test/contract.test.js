// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Contract test: the frontend in public/index.html and the API in src/server.js
// must agree. The real index.html is recovered verbatim from bch-faucet-web, so
// this catches drift in either direction without a browser.

import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const REPO = join(dirname(fileURLToPath(import.meta.url)), '..');

// Extract a single top-level `async function NAME(...){...}` body by brace matching.
function fnBody(src, name) {
  const start = src.indexOf(`async function ${name}`);
  if (start < 0) throw new Error(`function ${name} not found`);
  let i = src.indexOf('{', start);
  let depth = 0;
  for (; i < src.length; i++) {
    if (src[i] === '{') depth++;
    else if (src[i] === '}') { depth--; if (depth === 0) return src.slice(start, i + 1); }
  }
  throw new Error(`unbalanced braces in ${name}`);
}

const html = await readFile(join(REPO, 'public', 'index.html'), 'utf8');
const script = html.slice(html.lastIndexOf('<script>'));

// Every `data.<field>` the frontend reads off a JSON response.
function responseFields(src) {
  return [...new Set([...src.matchAll(/\bdata\.([A-Za-z_]\w*)/g)].map((m) => m[1]))];
}

// The endpoints the frontend calls.
const endpoints = [...new Set([...script.matchAll(/apiUrl\('([^']+)'\)/g)].map((m) => m[1]))];

test('the frontend calls exactly the endpoints the server serves', async () => {
  const server = await readFile(join(REPO, 'src', 'server.js'), 'utf8');
  for (const ep of endpoints) {
    // The frontend calls apiUrl('/x') and the server routes '/api/x'.
    assert.ok(server.includes(`'/api${ep}'`), `server does not handle /api${ep}`);
  }
  assert.deepEqual(
    endpoints.filter((e) => e.startsWith('/')).sort(),
    ['/claim', '/donate', '/status']
  );
});

test('/api/status provides every field the status poller reads', async () => {
  // The status poller is the block between loadStatus()'s braces.
  const fn = fnBody(script, 'loadStatus');
  const fields = responseFields(fn);
  assert.ok(fields.length >= 10, `expected many fields, found ${fields.length}`);

  // Drive the real status payload through the real createApp with a fake node.
  const { createApp } = await import('../src/server.js');
  const { FakeBchNode } = await import('./fake-node.js');
  const { BchNode } = await import('../src/rpc.js');
  const { Ledger } = await import('../src/ledger.js');
  const { mkdtemp, rm } = await import('node:fs/promises');
  const { tmpdir } = await import('node:os');

  const fake = await new FakeBchNode({ balance: 0.42 }).listen();
  const node = new BchNode({ url: fake.url, user: 'b', password: 'p' });
  const dir = await mkdtemp(join(tmpdir(), 'faucet-contract-'));
  const ledger = await new Ledger(join(dir, 'c.jsonl')).load();
  const log = { error() {}, warn() {}, info() {}, debug() {} };
  const cfg = {
    port: 0, host: '127.0.0.1', walletAccount: '*', rpcUrl: fake.url,
    rpcUser: 'b', rpcPassword: 'p', minClaimBch: 0.001, houseEdge: 0.05,
    claimIntervalMinutes: 30, sweepThresholdBch: 0.01, donationMinimumBch: 0.0001,
    sweepEnabled: false, sweepDestination: '', ledgerPath: join(dir, 'c.jsonl'),
    publicDir: join(REPO, 'public'), maxClaimPerHour: 100, trustProxy: false,
    logLevel: 'error', missing: [],
  };
  const { server } = createApp(cfg, { node, ledger, log });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${server.address().port}`;
  try {

  const status = await (await fetch(base + '/api/status')).json();
  const missing = fields.filter((f) => !(f in status));
  assert.deepEqual(missing, [], `/api/status is missing: ${missing.join(', ')}`);

  const donate = await (await fetch(base + '/api/donate')).json();
  const donateFn = fnBody(script, 'showDonateInfo');
  const donateMissing = responseFields(donateFn).filter((f) => !(f in donate));
  assert.deepEqual(donateMissing, [], `/api/donate is missing: ${donateMissing.join(', ')}`);

  // A claim response must satisfy the success branch. The error fields
  // (error/message/nextClaimAt) belong to the failure branch and are asserted
  // against a 429 response below.
  const { mintAddr } = await import('./helpers.js');
  const claim = await (await fetch(base + '/api/claim', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ address: mintAddr(5) }),
  })).json();
  const claimFn = fnBody(script, 'claim');
  const successFields = ['success', 'amount', 'txid'];
  const successMissing = successFields.filter((f) => !(f in claim));
  assert.deepEqual(successMissing, [], `/api/claim success is missing: ${successMissing.join(', ')}`);

  // The cooldown path must carry the fields the failure branch reads.
  const denied = await (await fetch(base + '/api/claim', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ address: mintAddr(5) }),
  })).json();
  // 'message' is a frontend fallback (data.error || data.message), so the
  // server only has to provide one of them; we provide 'error'.
  const errorFields = ['success', 'error', 'nextClaimAt'];
  const errorMissing = errorFields.filter((f) => !(f in denied));
  assert.deepEqual(errorMissing, [], `/api/claim denial is missing: ${errorMissing.join(', ')}`);
  assert.equal(denied.success, false);
  assert.ok(denied.nextClaimAt > Date.now());

  // Sanity: the fields the frontend actually reads on each branch.
  assert.ok(responseFields(claimFn).length > 0);

  } finally {
    server.closeAllConnections?.();
    server.close();
    await fake.close();
    await rm(dir, { recursive: true, force: true });
  }
});

test('the frontend element ids all exist in the markup', () => {
  const body = html.slice(0, html.lastIndexOf('<script>'));
  const used = [...new Set([...script.matchAll(/\$\('([^']+)'\)/g)].map((m) => m[1]))];
  const missing = used.filter((id) => !new RegExp(`id="${id}"`).test(body));
  assert.deepEqual(missing, [], `script references missing element ids: ${missing.join(', ')}`);
});

test('the frontend uses a same-origin relative API path', () => {
  assert.match(script, /const API = '\/api'/);
  // A hardcoded host would break the Caddy same-origin proxy the git log describes.
  assert.ok(!/https?:\/\/[a-z0-9.-]+\/api/.test(script), 'API base must not hardcode a host');
});
