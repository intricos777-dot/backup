#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode, Glyph Cluster) - collaborative work

import { loadConfig, Config } from "./config.js";
import { ConversationStore } from "./store.js";
import { LiaEngine } from "./lia.js";
import { createMemoryBridge } from "./memory-bridge.js";
import { LiaSupervisor } from "./supervisor/supervisor.js";
import { createLiaCoordinationClient, LiaCoordinationClient } from "./coordination-client.js";
import { createOfflineNodeNetwork, OfflineNodeNetwork } from "./offline-node-network.js";
import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";
import { homedir } from "node:os";

const supervisor = new LiaSupervisor();
let coordinationClient: LiaCoordinationClient | null = null;
let offlineNetwork: OfflineNodeNetwork | null = null;

function getOfflineNetwork(): OfflineNodeNetwork {
  if (!offlineNetwork) {
    const peers = (process.env.LIA_NODE_PEERS || "").split(",").map(s => s.trim()).filter(Boolean);
    offlineNetwork = createOfflineNodeNetwork({
      nodeName: process.env.LIA_NODE_NAME || "lia-node",
      role: (process.env.LIA_NODE_ROLE as any) || "orchestrator",
      host: process.env.LIA_NODE_HOST || "127.0.0.1",
      port: parseInt(process.env.LIA_NODE_PORT || "4137", 10),
      peers,
      capabilities: ["lia", "tasks", "offline-sync", "orchestration"],
    });
  }
  return offlineNetwork;
}

async function main() {
  const args = process.argv.slice(2);
  const cmd = args[0];

  const config = loadConfig();
  const store = new ConversationStore(config);
  const engine = new LiaEngine(config, store);

  if (cmd === "supervise" || cmd === "task") {
    const project = args[1] || "default";
    const title = args.slice(2).join(" ") || "untitled task";
    const task = supervisor.delegate(project, title, "");
    console.log(`Created ${task.id} in ${project}: ${title}`);
    console.log(supervisor.tracker_inst.summary());
    return;
  }

  if (cmd === "start") {
    const id = args[1];
    if (!id) { console.log("Usage: lia start <taskId> [assignee]"); process.exit(1); }
    const assignee = args[2] || "human";
    console.log(supervisor.tracker_inst.start(id, assignee) ? `Started ${id}` : `Unknown task: ${id}`);
    console.log(supervisor.tracker_inst.summary());
    return;
  }

  if (cmd === "done") {
    const id = args[1];
    const result = args.slice(2).join(" ") || "completed";
    if (!id) { console.log("Usage: lia done <taskId> [result]"); process.exit(1); }
    console.log(supervisor.tracker_inst.complete(id, result) ? `Completed ${id}` : `Unknown task: ${id}`);
    console.log(supervisor.tracker_inst.summary());
    return;
  }

  if (cmd === "fail") {
    const id = args[1];
    const reason = args.slice(2).join(" ") || "failed";
    if (!id) { console.log("Usage: lia fail <taskId> [reason]"); process.exit(1); }
    console.log(supervisor.tracker_inst.fail(id, reason) ? `Failed ${id}` : `Unknown task: ${id}`);
    console.log(supervisor.tracker_inst.summary());
    return;
  }

  if (cmd === "tasks") {
    const project = args[1];
    const tasks = project ? supervisor.tracker_inst.by_project(project) : supervisor.tracker_inst.all();
    console.log(supervisor.tracker_inst.summary());
    return;
  }

  if (cmd === "tasks-json") {
    console.log(supervisor.tracker_inst.to_json());
    return;
  }

  if (cmd === "delegate") {
    const project = args[1] || "default";
    const title = args[2] || "untitled task";
    const context = args.slice(3).join(" ") || "";
    const task = supervisor.delegate(project, title, context);
    supervisor.tracker_inst.start(task.id, "hermes-subagent");
    console.log(`Delegated ${task.id} in ${project}: ${title}`);
    console.log(supervisor.tracker_inst.summary());
    return;
  }

  // Offline node network commands
  if (cmd === "node-start") {
    const net = getOfflineNetwork();
    await net.start();
    console.log(net.summary());
    return;
  }
  if (cmd === "node-status") {
    console.log(getOfflineNetwork().summary());
    return;
  }
  if (cmd === "node-nodes") {
    const nodes = getOfflineNetwork().listNodes();
    console.log(`Nodes (${nodes.length}):`);
    for (const n of nodes) console.log(`  ${n.id} ${n.name} role=${n.role} status=${n.status} caps=${n.capabilities.join(",")}`);
    return;
  }
  if (cmd === "node-task" || cmd === "node-add-task") {
    const project = args[1] || "default";
    const title = args.slice(2).join(" ") || "untitled";
    const t = getOfflineNetwork().addTask({ project, title, description: title });
    console.log(`Queued ${t.id} [${t.project}] ${t.title}`);
    return;
  }
  if (cmd === "node-tasks") {
    const status = args[1] as any;
    const tasks = getOfflineNetwork().listTasks(status);
    console.log(`Tasks (${tasks.length}):`);
    for (const t of tasks) console.log(`  ${t.status.padEnd(9)} ${t.id} [${t.project}] ${t.title} -> ${t.assignedTo || "-"}`);
    return;
  }
  if (cmd === "node-claim") {
    const id = args[1];
    if (!id) { console.log("Usage: lia node-claim <taskId>"); process.exit(1); }
    const t = getOfflineNetwork().claimTask(id);
    console.log(t ? `Claimed ${t.id}` : `Cannot claim ${id}`);
    return;
  }
  if (cmd === "node-complete") {
    const id = args[1];
    const result = args.slice(2).join(" ") || "done";
    if (!id) { console.log("Usage: lia node-complete <taskId> [result]"); process.exit(1); }
    console.log(getOfflineNetwork().completeTask(id, result) ? `Completed ${id}` : `Not found: ${id}`);
    return;
  }
  if (cmd === "node-fail") {
    const id = args[1];
    const err = args.slice(2).join(" ") || "failed";
    if (!id) { console.log("Usage: lia node-fail <taskId> [error]"); process.exit(1); }
    console.log(getOfflineNetwork().failTask(id, err) ? `Failed ${id}` : `Not found: ${id}`);
    return;
  }
  if (cmd === "orchestrate") {
    // Dispatch a task to both local supervisor and offline network
    const project = args[1] || "default";
    const title = args.slice(2).join(" ") || "untitled";
    const local = supervisor.delegate(project, title, "");
    const net = getOfflineNetwork().addTask({ project, title, description: title, priority: 1 });
    console.log(`Orchestrated: local=${local.id} network=${net.id} [${project}] ${title}`);
    console.log(getOfflineNetwork().summary());
    return;
  }

  // Coordination commands
  if (cmd === "coord-connect") {
    await handleCoordConnect(args);
    return;
  }

  if (cmd === "coord-disconnect") {
    await handleCoordDisconnect();
    return;
  }

  if (cmd === "coord-agents") {
    await handleCoordAgents();
    return;
  }

  if (cmd === "coord-session-create") {
    await handleCoordSessionCreate(args);
    return;
  }

  if (cmd === "coord-session-join") {
    await handleCoordSessionJoin(args);
    return;
  }

  if (cmd === "coord-session-leave") {
    await handleCoordSessionLeave(args);
    return;
  }

  if (cmd === "coord-session-list") {
    await handleCoordSessionList(args);
    return;
  }

  if (cmd === "coord-session-msg") {
    await handleCoordSessionMessage(args);
    return;
  }

  if (cmd === "coord-send") {
    await handleCoordSend(args);
    return;
  }

  if (cmd === "coord-broadcast") {
    await handleCoordBroadcast(args);
    return;
  }

  if (cmd === "coord-subscribe") {
    await handleCoordSubscribe(args);
    return;
  }

  if (cmd === "coord-status") {
    await handleCoordStatus();
    return;
  }

  switch (cmd) {
    case "chat":
    case "c":
      await chatMode(engine);
      break;

    case "remember":
    case "r":
      const content = args.slice(1).join(" ");
      if (!content) {
        console.log("Usage: lia remember <content> [--tags tag1,tag2] [--hidden] [--encrypted]");
        process.exit(1);
      }
      const tags = extractTags(args);
      const visibility = extractVisibility(args);
      const entry = engine.remember(content, { tags, visibility });
      console.log(`Remembered: ${entry.id} (${entry.visibility})`);
      break;

    case "recall":
      const recallId = args[1];
      if (!recallId) {
        console.log("Usage: lia recall <id>");
        process.exit(1);
      }
      const recalled = engine.recall(recallId);
      if (recalled) {
        console.log(`[${recalled.id}] ${recalled.content}`);
        console.log(`Tags: ${recalled.tags.join(', ')} | Visibility: ${recalled.visibility}`);
      } else {
        console.log("Memory not found");
      }
      break;

    case "search":
    case "s":
      const query = args.slice(1).join(" ");
      if (!query) {
        console.log("Usage: lia search <query> [--hidden]");
        process.exit(1);
      }
      const includeHidden = args.includes("--hidden");
      const results = engine.searchMemories(query, includeHidden);
      console.log(`Found ${results.length} memories:`);
      for (const r of results.slice(0, 20)) {
        console.log(`  [${r.id}] ${r.content.slice(0, 100)}... (${r.tags.join(', ')})`);
      }
      break;

    case "list":
    case "ls":
      const vis = args.includes("--hidden") ? "hidden" : args.includes("--encrypted") ? "encrypted" : "public";
      const memories = engine.listMemories(vis as any);
      console.log(`${vis} memories (${memories.length}):`);
      for (const m of memories.slice(0, 30)) {
        console.log(`  [${m.id}] ${m.content.slice(0, 80)}... [${m.tags.join(', ')}]`);
      }
      break;

    case "stats":
      const stats = engine.getMemoryStats();
      console.log(`Total: ${stats.total} | Public: ${stats.public} | Hidden: ${stats.hidden} | Encrypted: ${stats.encrypted}`);
      break;

    case "forget":
      const forgetId = args[1];
      if (!forgetId) {
        console.log("Usage: lia forget <id>");
        process.exit(1);
      }
      console.log(engine.forgetMemory(forgetId) ? "Forgotten" : "Not found");
      break;

    case "hide":
      const hideId = args[1];
      if (!hideId) {
        console.log("Usage: lia hide <id>");
        process.exit(1);
      }
      console.log(engine.hideMemory(hideId) ? "Hidden" : "Not found");
      break;

    case "reveal":
      const revealId = args[1];
      if (!revealId) {
        console.log("Usage: lia reveal <id>");
        process.exit(1);
      }
      const revealed = engine.revealMemory(revealId);
      console.log(revealed ? "Revealed" : "Not found or not hidden");
      break;

    case "encrypt":
      const encryptId = args[1];
      if (!encryptId) {
        console.log("Usage: lia encrypt <id>");
        process.exit(1);
      }
      console.log(engine.encryptMemory(encryptId) ? "Encrypted" : "Not found");
      break;

    case "unlock":
      const passphrase = args[1] || await prompt("Enter passphrase: ");
      const hidden = engine.unlockHidden(passphrase);
      console.log(`Unlocked ${hidden.length} hidden memories`);
      break;

    case "export":
      const exported = engine.memoryBridge.exportPublic();
      console.log(exported);
      break;

    default:
      await chatMode(engine);
  }
}

async function chatMode(engine: LiaEngine) {
  console.log("Lia chat mode. Type 'exit' to quit, '/help' for commands.");
  console.log("Memory commands: /remember, /search, /recall, /stats, /list\n");

  const readline = await import("node:readline/promises");
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });

  while (true) {
    const input = await rl.question("> ");
    if (!input.trim()) continue;
    if (input === "exit" || input === "quit") break;

    if (input.startsWith("/")) {
      await handleSlashCommand(engine, input);
      continue;
    }

    const response = await engine.respond(input);
    console.log(`Lia: ${response}\n`);
  }

  rl.close();
}

async function handleSlashCommand(engine: LiaEngine, input: string) {
  const parts = input.slice(1).split(" ");
  const cmd = parts[0];
  const args = parts.slice(1);

  switch (cmd) {
    case "remember":
    case "r":
      if (args.length === 0) {
        console.log("Usage: /remember <content> [--tags a,b] [--hidden|--encrypted]");
        return;
      }
      const content = args.join(" ");
      const tags = extractTagsFromParts(parts);
      const visibility = extractVisibilityFromParts(parts);
      const entry = engine.remember(content, { tags, visibility });
      console.log(`Remembered: ${entry.id} (${entry.visibility})`);
      break;

    case "search":
    case "s":
      if (args.length === 0) {
        console.log("Usage: /search <query> [--hidden]");
        return;
      }
      const query = args.join(" ");
      const includeHidden = args.includes("--hidden");
      const results = engine.searchMemories(query, includeHidden);
      console.log(`Found ${results.length}:`);
      for (const r of results.slice(0, 10)) {
        console.log(`  [${r.id}] ${r.content.slice(0, 80)}...`);
      }
      break;

    case "recall":
      if (args.length === 0) {
        console.log("Usage: /recall <id>");
        return;
      }
      const recalled = engine.recall(args[0]);
      if (recalled) console.log(`[${recalled.id}] ${recalled.content}`);
      else console.log("Not found");
      break;

    case "stats":
      const stats = engine.getMemoryStats();
      console.log(`Total: ${stats.total} | Public: ${stats.public} | Hidden: ${stats.hidden} | Encrypted: ${stats.encrypted}`);
      break;

    case "list":
    case "ls":
      const vis = args.includes("--hidden") ? "hidden" : args.includes("--encrypted") ? "encrypted" : "public";
      const memories = engine.listMemories(vis as any);
      console.log(`${vis} (${memories.length}):`);
      for (const m of memories.slice(0, 20)) {
        console.log(`  [${m.id}] ${m.content.slice(0, 60)}... [${m.tags.join(', ')}]`);
      }
      break;

    case "hide":
      if (args.length === 0) {
        console.log("Usage: /hide <id>");
        return;
      }
      console.log(engine.hideMemory(args[0]) ? "Hidden" : "Not found");
      break;

    case "reveal":
      if (args.length === 0) {
        console.log("Usage: /reveal <id>");
        return;
      }
      console.log(engine.revealMemory(args[0]) ? "Revealed" : "Not found or not hidden");
      break;

    case "encrypt":
      if (args.length === 0) {
        console.log("Usage: /encrypt <id>");
        return;
      }
      console.log(engine.encryptMemory(args[0]) ? "Encrypted" : "Not found");
      break;

    case "forget":
      if (args.length === 0) {
        console.log("Usage: /forget <id>");
        return;
      }
      console.log(engine.forgetMemory(args[0]) ? "Forgotten" : "Not found");
      break;

    case "unlock":
      const pass = args[0] || await prompt("Passphrase: ");
      const hidden = engine.unlockHidden(pass);
      console.log(`Unlocked ${hidden.length} hidden memories`);
      break;

    case "export":
      console.log(engine.exportPublic());
      break;

    case "help":
    case "h":
      console.log(`
Commands:
  /remember <text> [--tags a,b] [--hidden|--encrypted]  - Store memory
  /search <query> [--hidden]                             - Search memories
  /recall <id>                                           - View memory
  /stats                                                 - Show stats
  /list [--hidden|--encrypted]                           - List memories
  /hide <id>                                             - Hide memory
  /reveal <id>                                           - Reveal hidden memory
  /encrypt <id>                                          - Encrypt memory
  /forget <id>                                           - Delete memory
  /unlock <passphrase>                                   - Unlock hidden
  /export                                                - Export public
  /help                                                  - This help
      `);
      break;

    default:
      console.log(`Unknown command: ${cmd}. Type /help`);
  }
}

function extractTags(args: string[]): string[] {
  const tagArg = args.find(a => a.startsWith("--tags"));
  if (!tagArg) return [];
  const eqIdx = tagArg.indexOf("=");
  if (eqIdx >= 0) return tagArg.slice(eqIdx + 1).split(",");
  // Handle --tags tag1,tag2 format
  const idx = args.indexOf("--tags");
  return idx >= 0 && idx + 1 < args.length ? args[idx + 1].split(",") : [];
}

function extractVisibility(args: string[]): 'public' | 'hidden' | 'encrypted' {
  if (args.includes("--hidden")) return "hidden";
  if (args.includes("--encrypted")) return "encrypted";
  return "public";
}

function extractTagsFromParts(parts: string[]): string[] {
  const tagPart = parts.find(p => p.startsWith("--tags"));
  return tagPart ? tagPart.split("=")[1].split(",") : [];
}

function extractVisibilityFromParts(parts: string[]): 'public' | 'hidden' | 'encrypted' {
  if (parts.includes("--hidden")) return "hidden";
  if (parts.includes("--encrypted")) return "encrypted";
  return "public";
}

async function prompt(msg: string): Promise<string> {
  const readline = await import("node:readline/promises");
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  const answer = await rl.question(msg);
  rl.close();
  return answer;
}

// ─── Coordination Handlers ────────────────────────────────────────

async function handleCoordConnect(args: string[]): Promise<void> {
  const serverUrl = args[1] || 'ws://localhost:4126/ws';
  const envFile = join(homedir(), '.config', 'coordination-server', 'agents', 'lia.env');
  let secret = args[2] || process.env.LIA_COORD_SECRET;
  if (!secret && existsSync(envFile)) {
    const m = readFileSync(envFile, 'utf-8').match(/^COORD_AGENT_SECRET=(.*)$/m);
    if (m) secret = m[1].trim();
  }
  const agentId = process.env.LIA_COORD_AGENT_ID || 'lia';

  if (!secret) {
    console.log("Usage: lia coord-connect <serverUrl> [secret]");
    console.log("  Or set LIA_COORD_SECRET, or enrol 'lia' (see coordination-server/enrol-agents.sh)");
    process.exit(1);
  }
  
  try {
    coordinationClient = createLiaCoordinationClient({
      serverUrl,
      agentId,
      name: 'Lia',
      type: 'assistant',
      version: '1.0.0',
      secret,
      capabilities: ['memory', 'chat', 'tasks', 'supervisor']
    });
    
    console.log(`[coord] Connecting to ${serverUrl} as ${agentId}...`);
    await coordinationClient.connect();
    console.log(`[coord] Connected as ${agentId}`);
  } catch (e: any) {
    console.error(`[coord] Connection failed: ${e.message}`);
    process.exit(1);
  }
}

async function handleCoordDisconnect(): Promise<void> {
  if (!coordinationClient) {
    console.log("[coord] Not connected");
    return;
  }
  
  coordinationClient.disconnect();
  coordinationClient = null;
  console.log("[coord] Disconnected");
}

async function handleCoordAgents(): Promise<void> {
  if (!coordinationClient?.isConnected()) {
    console.log("[coord] Not connected. Run 'lia coord-connect' first.");
    return;
  }
  
  try {
    const result = await coordinationClient.listAgents();
    console.log(`[coord] Agents (${result.agents.length}):`);
    for (const agent of result.agents) {
      console.log(`  ${agent.id} (${agent.type}) - ${agent.status} - caps: ${agent.capabilities.join(', ')}`);
    }
  } catch (e: any) {
    console.error(`[coord] Failed to list agents: ${e.message}`);
  }
}

async function handleCoordSessionCreate(args: string[]): Promise<void> {
  if (!coordinationClient?.isConnected()) {
    console.log("[coord] Not connected. Run 'lia coord-connect' first.");
    return;
  }
  
  const name = args[1] || `lia-session-${Date.now()}`;
  const description = args[2] || '';
  const visibility = (args.includes('--public') ? 'public' : args.includes('--shared') ? 'shared' : 'private') as 'private' | 'shared' | 'public';
  
  try {
    const session = await coordinationClient.createSession({ name, description, visibility });
    console.log(`[coord] Created session: ${session.id}`);
    console.log(`  Name: ${session.name}`);
    console.log(`  Visibility: ${session.visibility}`);
  } catch (e: any) {
    console.error(`[coord] Failed to create session: ${e.message}`);
  }
}

async function handleCoordSessionJoin(args: string[]): Promise<void> {
  if (!coordinationClient?.isConnected()) {
    console.log("[coord] Not connected. Run 'lia coord-connect' first.");
    return;
  }
  
  const sessionId = args[1];
  if (!sessionId) {
    console.log("Usage: lia coord-session-join <sessionId>");
    return;
  }
  
  try {
    const success = await coordinationClient.joinSession(sessionId);
    if (success) {
      console.log(`[coord] Joined session: ${sessionId}`);
    } else {
      console.log(`[coord] Failed to join session: ${sessionId}`);
    }
  } catch (e: any) {
    console.error(`[coord] Failed to join session: ${e.message}`);
  }
}

async function handleCoordSessionLeave(args: string[]): Promise<void> {
  if (!coordinationClient?.isConnected()) {
    console.log("[coord] Not connected. Run 'lia coord-connect' first.");
    return;
  }
  
  const sessionId = args[1];
  if (!sessionId) {
    console.log("Usage: lia coord-session-leave <sessionId>");
    return;
  }
  
  try {
    const success = await coordinationClient.leaveSession(sessionId);
    if (success) {
      console.log(`[coord] Left session: ${sessionId}`);
    } else {
      console.log(`[coord] Failed to leave session: ${sessionId}`);
    }
  } catch (e: any) {
    console.error(`[coord] Failed to leave session: ${e.message}`);
  }
}

async function handleCoordSessionList(args: string[]): Promise<void> {
  if (!coordinationClient?.isConnected()) {
    console.log("[coord] Not connected. Run 'lia coord-connect' first.");
    return;
  }
  
  const visibility = args.includes('--public') ? 'public' : args.includes('--shared') ? 'shared' : undefined;
  const participant = args.includes('--mine') ? coordinationClient.getAgentId() : undefined;
  
  try {
    const result = await coordinationClient.listSessions({ visibility, participant });
    console.log(`[coord] Sessions (${result.sessions.length}):`);
    for (const session of result.sessions) {
      console.log(`  ${session.id} - ${session.name} (${session.visibility}) - ${session.participants.length} participants`);
    }
  } catch (e: any) {
    console.error(`[coord] Failed to list sessions: ${e.message}`);
  }
}

async function handleCoordSessionMessage(args: string[]): Promise<void> {
  if (!coordinationClient?.isConnected()) {
    console.log("[coord] Not connected. Run 'lia coord-connect' first.");
    return;
  }
  
  const sessionId = args[1];
  const content = args.slice(2).join(' ');
  if (!sessionId || !content) {
    console.log("Usage: lia coord-session-msg <sessionId> <message>");
    return;
  }
  
  try {
    const success = await coordinationClient.sendSessionMessage(sessionId, { text: content, from: 'lia-cli' });
    if (success) {
      console.log(`[coord] Message sent to session ${sessionId}`);
    } else {
      console.log(`[coord] Failed to send message`);
    }
  } catch (e: any) {
    console.error(`[coord] Failed to send message: ${e.message}`);
  }
}

async function handleCoordSend(args: string[]): Promise<void> {
  if (!coordinationClient?.isConnected()) {
    console.log("[coord] Not connected. Run 'lia coord-connect' first.");
    return;
  }
  
  const targetId = args[1];
  const message = args.slice(2).join(' ');
  if (!targetId || !message) {
    console.log("Usage: lia coord-send <agentId> <message>");
    return;
  }
  
  try {
    const success = await coordinationClient.sendDirectMessage(targetId, { text: message, from: 'lia-cli' });
    if (success) {
      console.log(`[coord] Message sent to ${targetId}`);
    } else {
      console.log(`[coord] Failed to send message`);
    }
  } catch (e: any) {
    console.error(`[coord] Failed to send message: ${e.message}`);
  }
}

async function handleCoordBroadcast(args: string[]): Promise<void> {
  if (!coordinationClient?.isConnected()) {
    console.log("[coord] Not connected. Run 'lia coord-connect' first.");
    return;
  }
  
  const message = args.slice(1).join(' ');
  if (!message) {
    console.log("Usage: lia coord-broadcast <message>");
    return;
  }
  
  try {
    const result = await coordinationClient.broadcast({ text: message, from: 'lia-cli' });
    console.log(`[coord] Broadcast sent to ${result.recipients} agents`);
  } catch (e: any) {
    console.error(`[coord] Failed to broadcast: ${e.message}`);
  }
}

async function handleCoordSubscribe(args: string[]): Promise<void> {
  if (!coordinationClient?.isConnected()) {
    console.log("[coord] Not connected. Run 'lia coord-connect' first.");
    return;
  }
  
  const channel = args[1];
  const action = args[2] || 'subscribe';
  if (!channel) {
    console.log("Usage: lia coord-subscribe <channel> [subscribe|unsubscribe]");
    return;
  }
  
  try {
    if (action === 'unsubscribe') {
      await coordinationClient.unsubscribe(channel);
      console.log(`[coord] Unsubscribed from ${channel}`);
    } else {
      await coordinationClient.subscribe(channel);
      console.log(`[coord] Subscribed to ${channel}`);
    }
  } catch (e: any) {
    console.error(`[coord] Failed to ${action}: ${e.message}`);
  }
}

async function handleCoordStatus(): Promise<void> {
  if (!coordinationClient) {
    console.log("[coord] Not initialized");
    return;
  }
  
  console.log(`[coord] Connected: ${coordinationClient.isConnected()}`);
  console.log(`[coord] Agent ID: ${coordinationClient.getAgentId()}`);
}

main().catch(console.error);