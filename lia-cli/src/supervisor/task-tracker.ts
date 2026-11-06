// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
export interface Task {
  id: string;
  project: string;
  title: string;
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  assignee?: string;
  result?: string;
  created_at: string;
  updated_at: string;
}

import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const DATA_DIR = join(__dirname, '../../data/supervisor');
const TASKS_FILE = join(DATA_DIR, 'tasks.json');

if (!existsSync(DATA_DIR)) mkdirSync(DATA_DIR, { recursive: true });

export class TaskTracker {
  private tasks: Map<string, Task> = new Map();
  private next_id = 1;

  constructor() {
    this.load();
  }

  private load() {
    if (!existsSync(TASKS_FILE)) return;
    try {
      const data = JSON.parse(readFileSync(TASKS_FILE, 'utf8'));
      this.tasks = new Map(data.tasks || []);
      this.next_id = data.next_id || 1;
    } catch {
      // ignore corrupt file
    }
  }

  private save() {
    const payload = {
      tasks: Array.from(this.tasks.entries()),
      next_id: this.next_id
    };
    writeFileSync(TASKS_FILE, JSON.stringify(payload, null, 2));
  }

  add(project: string, title: string): Task {
    const id = `task-${this.next_id++}`;
    const now = new Date().toISOString();
    const task: Task = { id, project, title, status: 'pending', created_at: now, updated_at: now };
    this.tasks.set(id, task);
    this.save();
    return task;
  }

  start(id: string, assignee: string): boolean {
    const t = this.tasks.get(id);
    if (!t) return false;
    t.status = 'in_progress';
    t.assignee = assignee;
    t.updated_at = new Date().toISOString();
    this.save();
    return true;
  }

  complete(id: string, result: string): boolean {
    const t = this.tasks.get(id);
    if (!t) return false;
    t.status = 'completed';
    t.result = result;
    t.updated_at = new Date().toISOString();
    this.save();
    return true;
  }

  fail(id: string, reason: string): boolean {
    const t = this.tasks.get(id);
    if (!t) return false;
    t.status = 'failed';
    t.result = reason;
    t.updated_at = new Date().toISOString();
    this.save();
    return true;
  }

  get(id: string): Task | undefined { return this.tasks.get(id); }
  all(): Task[] { return Array.from(this.tasks.values()).sort((a,b) => a.created_at.localeCompare(b.created_at)); }
  pending(): Task[] { return this.all().filter(t => t.status === 'pending'); }
  in_progress(): Task[] { return this.all().filter(t => t.status === 'in_progress'); }
  completed(): Task[] { return this.all().filter(t => t.status === 'completed'); }
  failed(): Task[] { return this.all().filter(t => t.status === 'failed'); }
  by_project(project: string): Task[] { return this.all().filter(t => t.project === project); }

  summary(): string {
    const lines: string[] = ['=== Lia Supervisor ==='];
    const projects = new Set(this.all().map(t => t.project));
    for (const p of projects) {
      const pts = this.by_project(p);
      lines.push(`\n[${p}]`);
      for (const t of pts) {
        const marker = t.status === 'completed' ? '✓' : t.status === 'failed' ? '✗' : t.status === 'in_progress' ? '→' : '○';
        lines.push(`  ${marker} ${t.id}: ${t.title} (${t.assignee || 'unassigned'})`);
        if (t.result) lines.push(`    result: ${t.result.slice(0, 120)}`);
      }
    }
    return lines.join('\n');
  }

  to_json(): string {
    return JSON.stringify(this.all(), null, 2);
  }
}
