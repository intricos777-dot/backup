#!/usr/bin/env node
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work

import { loadConfig, Config } from "./config.js";
import { ConversationStore } from "./store.js";
import { LiaEngine } from "./lia.js";
import { createMemoryBridge } from "./memory-bridge.js";

async function main() {
  const args = process.argv.slice(2);
  const cmd = args[0];

  const config = loadConfig();
  const store = new ConversationStore(config);
  const engine = new LiaEngine(config, store);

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

    case "chat":
    case "c":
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
        console.log("Usage: /remember <content> [--tags tag1,tag2] [--hidden|--encrypted]");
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

main().catch(console.error);