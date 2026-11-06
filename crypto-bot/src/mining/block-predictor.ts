#!/usr/bin/env tsx
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { spawn } from 'node:child_process';

const DATA_DIR = '/var/lib/block-predictor';

interface CoinStats {
  coin: string;
  hashrate: string;
  shares: number;
  lastBlock: string;
}

function parseJournal(coin: string): Promise<CoinStats> {
  const service = `cpuminer-${coin}`;
  try {
    const child = spawn('journalctl', ['-u', service, '--no-pager', '-n', '50', '-o', 'short-iso'], {
      stdio: ['pipe', 'pipe', 'pipe'],
    });
    let stdout = '';
    child.stdout.on('data', (d) => { stdout += d.toString(); });
    return new Promise((resolve) => {
      child.on('close', () => {
        const hashrate = stdout.match(/TTF @ ([0-9.]+)/)?.[1] || '0';
        const shares = (stdout.match(/accepted/g) || []).length;
        resolve({ coin, hashrate: hashrate || '0', shares, lastBlock: new Date().toISOString() });
      });
    });
  } catch {
    return Promise.resolve({ coin, hashrate: '0', shares: 0, lastBlock: new Date().toISOString() });
  }
}

async function main() {
  const coins = ['LTC', 'DOGE'];
  console.log('=== Block Predictor ===');
  for (const coin of coins) {
    const stats = await parseJournal(coin);
    console.log(`${coin}: ${stats.hashrate} KH/s, ${stats.shares} shares`);
  }
}

main().catch(console.error);
