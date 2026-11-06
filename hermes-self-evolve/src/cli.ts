#!/usr/bin/env tsx
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { HermesSupervisor } from './supervisor.js';
import { recordEvent, suggest, summary, prune, exportPatterns } from './evolver.js';

const supervisor = new HermesSupervisor();
const args = process.argv.slice(2);
const cmd = args[0];

if (cmd === 'delegate' || cmd === 'task') {
  const project = args[1] || 'default';
  const title = args.slice(2).join(' ') || 'untitled task';
  const task = supervisor.delegate(project, title);
  console.log(`Created ${task.id} in ${project}: ${title}`);
  console.log(supervisor.summary());
} else if (cmd === 'start') {
  const id = args[1];
  const assignee = args[2] || 'hermes-agent';
  console.log(supervisor.start(id, assignee) ? `Started ${id}` : `Unknown task: ${id}`);
  console.log(supervisor.summary());
} else if (cmd === 'done') {
  const id = args[1];
  const result = args.slice(2).join(' ') || 'completed';
  console.log(supervisor.complete(id, result) ? `Completed ${id}` : `Unknown task: ${id}`);
  console.log(supervisor.summary());
} else if (cmd === 'fail') {
  const id = args[1];
  const reason = args.slice(2).join(' ') || 'failed';
  console.log(supervisor.fail(id, reason) ? `Failed ${id}` : `Unknown task: ${id}`);
  console.log(supervisor.summary());
} else if (cmd === 'tasks') {
  console.log(supervisor.summary());
} else if (cmd === 'tasks-json') {
  console.log(supervisor.to_json());
} else if (cmd === 'evolve') {
  const result = supervisor.learn_from_history();
  console.log('Evolve complete:', result);
  console.log('Summary:', summary());
} else if (cmd === 'suggest') {
  const trigger = args[1] || 'task:create';
  const p = suggest(trigger);
  console.log('Trigger:', trigger);
  console.log('Suggestion:', p || 'none');
} else if (cmd === 'prune') {
  const older = parseInt(args[1] || '30', 10);
  const res = prune(older);
  console.log(`Pruned patterns older than ${older} days. Kept: ${res.kept}`);
} else if (cmd === 'export') {
  const path = exportPatterns();
  console.log('Patterns exported to:', path);
} else {
  console.log('Hermes Self-Evolve CLI');
  console.log('Commands: delegate, start, done, fail, tasks, evolve, suggest, prune, export');
}
