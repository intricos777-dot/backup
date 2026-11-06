// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';

const __dirname = dirname(fileURLToPath(import.meta.url));
const HOME = process.env.HOME || '.';
const DATA_DIR = resolve(HOME, '.hermes-self-evolve');
const MEMORY_FILE = resolve(DATA_DIR, 'memory.json');
const PATTERNS_FILE = resolve(DATA_DIR, 'patterns.json');

if (!existsSync(DATA_DIR)) mkdirSync(DATA_DIR, { recursive: true });

export interface Pattern {
  trigger: string;
  action: string;
  confidence: number;
  count: number;
  last_seen: string;
}

export interface EvolverMemory {
  version: string;
  patterns: Pattern[];
  learned_behaviors: Record<string, unknown>;
  stats: { total_events: number; last_evolve: string };
}

function now() { return new Date().toISOString(); }

function loadMemory(): EvolverMemory {
  if (!existsSync(MEMORY_FILE)) {
    return {
      version: '1.0.0',
      patterns: [],
      learned_behaviors: {},
      stats: { total_events: 0, last_evolve: now() },
    };
  }
  return JSON.parse(readFileSync(MEMORY_FILE, 'utf8'));
}

function saveMemory(mem: EvolverMemory) {
  mem.stats.last_evolve = now();
  writeFileSync(MEMORY_FILE, JSON.stringify(mem, null, 2));
}

export function recordEvent(trigger: string, action: string, context?: Record<string, unknown>) {
  const mem = loadMemory();
  mem.stats.total_events += 1;

  const key = `${trigger}::${action}`;
  const existing = mem.patterns.find(p => p.trigger === trigger && p.action === action);
  if (existing) {
    existing.count += 1;
    existing.confidence = Math.min(0.99, existing.confidence + 0.01);
    existing.last_seen = now();
  } else {
    mem.patterns.push({
      trigger,
      action,
      confidence: 0.5,
      count: 1,
      last_seen: now(),
    });
  }

  if (context) {
    const ctxKey = `ctx:${createHash('sha3-256').update(JSON.stringify(context)).digest().toString('hex').slice(0, 12)}`;
    mem.learned_behaviors[ctxKey] = { ...context, learned_at: now() };
  }

  saveMemory(mem);
  return mem;
}

export function suggest(trigger: string): Pattern | undefined {
  const mem = loadMemory();
  const matches = mem.patterns
    .filter(p => p.trigger === trigger)
    .sort((a, b) => b.confidence - a.confidence || b.count - a.count);
  return matches[0];
}

export function summary() {
  const mem = loadMemory();
  return {
    version: mem.version,
    total_patterns: mem.patterns.length,
    total_events: mem.stats.total_events,
    last_evolve: mem.stats.last_evolve,
    top_patterns: mem.patterns.slice().sort((a,b) => b.count - a.count).slice(0, 5),
  };
}

export function prune(older_than_days = 30) {
  const mem = loadMemory();
  const cutoff = Date.now() - older_than_days * 86400000;
  mem.patterns = mem.patterns.filter(p => new Date(p.last_seen).getTime() > cutoff);
  saveMemory(mem);
  return { kept: mem.patterns.length };
}

export function exportPatterns() {
  const mem = loadMemory();
  writeFileSync(PATTERNS_FILE, JSON.stringify(mem.patterns, null, 2));
  return PATTERNS_FILE;
}
