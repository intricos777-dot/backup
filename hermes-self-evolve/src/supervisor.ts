// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { recordEvent, type Pattern, type EvolverMemory } from './evolver.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const LIA_TASKS = resolve(__dirname, '../../data/supervisor/tasks.json');

export interface LiaTask {
  id: string;
  project: string;
  title: string;
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  assignee?: string;
  result?: string;
  created_at: string;
  updated_at: string;
}

export class HermesSupervisor {
  private tasks: Map<string, LiaTask> = new Map();
  private next_id = 1;

  constructor() { this.load(); }

  private load() {
    if (!existsSync(LIA_TASKS)) {
      mkdirSync(dirname(LIA_TASKS), { recursive: true });
      return;
    }
    try {
      const data = JSON.parse(readFileSync(LIA_TASKS, 'utf8'));
      this.tasks = new Map(data.tasks || []);
      this.next_id = data.next_id || 1;
    } catch { /* ignore */ }
  }

  private save() {
    writeFileSync(LIA_TASKS, JSON.stringify({
      tasks: Array.from(this.tasks.entries()),
      next_id: this.next_id,
    }, null, 2));
  }

  delegate(project: string, title: string, context = ''): LiaTask {
    const id = `task-${this.next_id++}`;
    const task: LiaTask = {
      id, project, title, status: 'pending',
      created_at: new Date().toISOString(), updated_at: new Date().toISOString(),
    };
    this.tasks.set(id, task);
    this.save();
    recordEvent('task:create', `${project}:${title}`, { task_id: id, context });
    return task;
  }

  start(id: string, assignee = 'hermes-agent'): boolean {
    const t = this.tasks.get(id);
    if (!t) return false;
    t.status = 'in_progress';
    t.assignee = assignee;
    t.updated_at = new Date().toISOString();
    this.save();
    recordEvent('task:start', id, { assignee });
    return true;
  }

  complete(id: string, result = 'completed'): boolean {
    const t = this.tasks.get(id);
    if (!t) return false;
    t.status = 'completed';
    t.result = result;
    t.updated_at = new Date().toISOString();
    this.save();
    recordEvent('task:complete', id, { result_length: String(result).length });
    return true;
  }

  fail(id: string, reason = 'failed'): boolean {
    const t = this.tasks.get(id);
    if (!t) return false;
    t.status = 'failed';
    t.result = reason;
    t.updated_at = new Date().toISOString();
    this.save();
    recordEvent('task:fail', id, { reason });
    return true;
  }

  all(): LiaTask[] { return Array.from(this.tasks.values()).sort((a,b) => a.created_at.localeCompare(b.created_at)); }
  pending(): LiaTask[] { return this.all().filter(t => t.status === 'pending'); }
  in_progress(): LiaTask[] { return this.all().filter(t => t.status === 'in_progress'); }
  completed(): LiaTask[] { return this.all().filter(t => t.status === 'completed'); }
  failed(): LiaTask[] { return this.all().filter(t => t.status === 'failed'); }
  by_project(project: string): LiaTask[] { return this.all().filter(t => t.project === project); }

  summary(): string {
    const lines: string[] = ['=== Hermes Supervisor ==='];
    const projects = new Set(this.all().map(t => t.project));
    for (const p of projects) {
      const pts = this.by_project(p);
      lines.push(`[${p}]`);
      for (const t of pts) {
        const marker = t.status === 'completed' ? '✓' : t.status === 'failed' ? '✗' : t.status === 'in_progress' ? '→' : '○';
        lines.push(`  ${marker} ${t.id}: ${t.title} (${t.assignee || 'unassigned'})`);
        if (t.result) lines.push(`    result: ${String(t.result).slice(0, 120)}`);
      }
    }
    return lines.join('\n');
  }

  to_json(): string { return JSON.stringify(this.all(), null, 2); }

  learn_from_history() {
    const mem = loadMemory();
    const completed = this.completed();
    const failed = this.failed();
    recordEvent('history:review', 'completed', { count: String(completed.length) });
    recordEvent('history:review', 'failed', { count: String(failed.length) });
    return { completed: completed.length, failed: failed.length, patterns: mem.patterns.length };
  }
}

function loadMemory(): EvolverMemory {
  if (!existsSync(MEMORY_FILE)) {
    return {
      version: '1.0.0',
      patterns: [],
      learned_behaviors: {},
      stats: { total_events: 0, last_evolve: new Date().toISOString() },
    };
  }
  return JSON.parse(readFileSync(MEMORY_FILE, 'utf8'));
}
