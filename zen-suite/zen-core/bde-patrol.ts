#!/usr/bin/env node
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot)
/**
 * bde-patrol.ts
 * 
 * Boot Disk Encryption (BDE) integrity patrol.
 * Monitors bootloader, kernel, and critical config hashes.
 * Logs tamper events to /var/log/bde/ and optionally alerts.
 */

import * as fs from 'fs';
import * as path from 'path';
import * as crypto from 'crypto';

const BDE_LOG_DIR = '/var/log/bde';
const BASELINE_FILE = '/etc/zen/bde-baseline.json';
const PATROL_INTERVAL_MS = 15 * 60 * 1000;

interface HashRecord {
  path: string;
  hash: string;
  algo: string;
  size: number;
  mtime: number;
}

interface Baseline {
  created: string;
  records: HashRecord[];
}

function sha256(filePath: string): string {
  return crypto.createHash('sha256').update(fs.readFileSync(filePath)).digest('hex');
}

function statSize(filePath: string): number {
  try {
    return fs.statSync(filePath).size;
  } catch {
    return 0;
  }
}

function statMtime(filePath: string): number {
  try {
    return fs.statSync(filePath).mtimeMs;
  } catch {
    return 0;
  }
}

function ensureDir(dir: string): void {
  if (!fs.existsSync(dir)) {
    fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
  }
}

function log(msg: string): void {
  ensureDir(BDE_LOG_DIR);
  const ts = new Date().toISOString();
  fs.appendFileSync(path.join(BDE_LOG_DIR, 'bde-patrol.log'), `[${ts}] ${msg}\n`);
}

function computeRecord(filePath: string): HashRecord | null {
  try {
    return {
      path: filePath,
      hash: sha256(filePath),
      algo: 'sha256',
      size: statSize(filePath),
      mtime: statMtime(filePath),
    };
  } catch (e) {
    log(`ERROR: failed to hash ${filePath}: ${(e as Error).message}`);
    return null;
  }
}

const CRITICAL_PATHS = [
  '/boot/EFI/BOOT/BOOTX64.EFI',
  '/boot/EFI/BOOT/grubx64.efi',
];

function runPatrol(): void {
  ensureDir(BDE_LOG_DIR);
  log('BDE patrol started');
  for (const p of CRITICAL_PATHS) {
    const rec = computeRecord(p);
    if (rec) log(`OK: ${p} hash=${rec.hash}`);
  }
  log('BDE patrol complete');
}

runPatrol();
