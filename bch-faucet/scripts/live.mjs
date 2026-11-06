// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
// Serve the faucet against the fake node and hold it, for browser checks.
import { spawn } from 'node:child_process';
import { setTimeout as sleep } from 'node:timers/promises';
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { FakeBchNode } from '../test/fake-node.js';
import { mintAddr } from '../test/helpers.js';

const REPO = join(dirname(fileURLToPath(import.meta.url)), '..');
const fake = await new FakeBchNode({ balance: 0.5, chain: 'regtest' }).listen();
const dataDir = await mkdtemp(join(tmpdir(), 'faucet-live-'));

const child = spawn(process.execPath, [join(REPO, 'src', 'server.js')], {
  env: {
    ...process.env,
    BCH_RPC_URL: fake.url, BCH_RPC_USER: 'bch', BCH_RPC_PASSWORD: 'live',
    HOST: '127.0.0.1', PORT: '3401',
    LEDGER_PATH: join(dataDir, 'claims.jsonl'),
    PUBLIC_DIR: join(REPO, 'public'),
    FAUCET_MIN_CLAIM_BCH: '0.001', FAUCET_HOUSE_EDGE: '0.05',
    FAUCET_CLAIM_INTERVAL_MINUTES: '30', FAUCET_SWEEP_THRESHOLD_BCH: '0.01',
    SWEEP_ENABLED: 'false', LOG_LEVEL: 'warn',
  },
  stdio: ['ignore', 'inherit', 'inherit'],
});

for (let i = 0; i < 60; i++) {
  try { if ((await fetch('http://127.0.0.1:3401/api/health')).ok) break; } catch {}
  await sleep(200);
}
console.log('READY  claim address:', mintAddr(77));
const stop = async () => { child.kill('SIGTERM'); await fake.close(); process.exit(0); };
process.on('SIGTERM', stop); process.on('SIGINT', stop);
setInterval(() => {}, 1 << 30);
