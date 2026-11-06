// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "fs";
import { dirname } from "path";
import { Config } from "./config.js";

export interface ChatMessage {
  role: "user" | "lia" | "system";
  content: string;
  timestamp: string;
}

export interface Conversation {
  id: string;
  created: string;
  updated: string;
  summary: string;
  messages: ChatMessage[];
}

export class ConversationStore {
  private file: string;
  private convos: Conversation[];
  private currentId: string | null;

  constructor(config: Config) {
    this.file = config.historyFile;
    this.convos = [];
    this.currentId = null;
    this.ensureDir();
    this.load();
  }

  private ensureDir() {
    const dir = dirname(this.file);
    if (!existsSync(dir)) mkdirSync(dir, { recursive: true });
  }

  private load() {
    if (!existsSync(this.file)) return;
    const raw = readFileSync(this.file, "utf-8").trim();
    if (!raw) return;
    this.convos = raw.split("\n").map((l) => JSON.parse(l));
  }

  private save() {
    this.ensureDir();
    const data = this.convos.map((c) => JSON.stringify(c)).join("\n");
    writeFileSync(this.file, data + "\n");
  }

  newConversation(): string {
    const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    const now = new Date().toISOString();
    const conv: Conversation = {
      id,
      created: now,
      updated: now,
      summary: "New conversation",
      messages: [],
    };
    this.convos.push(conv);
    this.currentId = id;
    this.save();
    return id;
  }

  getCurrent(): Conversation | null {
    if (!this.currentId) return null;
    return this.convos.find((c) => c.id === this.currentId) || null;
  }

  setCurrent(id: string): boolean {
    const found = this.convos.find((c) => c.id === id);
    if (!found) return false;
    this.currentId = id;
    return true;
  }

  addMessage(msg: ChatMessage) {
    let conv = this.getCurrent();
    if (!conv) {
      const id = this.newConversation();
      conv = this.convos.find((c) => c.id === id)!;
    }
    conv.messages.push(msg);
    conv.updated = new Date().toISOString();
    const firstUser = conv.messages.find((m) => m.role === "user");
    if (firstUser) {
      conv.summary = firstUser.content.slice(0, 60) + (firstUser.content.length > 60 ? "..." : "");
    }
    this.save();
  }

  getHistory(id?: string): ChatMessage[] {
    if (id) {
      const conv = this.convos.find((c) => c.id === id);
      return conv?.messages || [];
    }
    const current = this.getCurrent();
    return current?.messages || [];
  }

  listConversations(): Conversation[] {
    return [...this.convos].reverse();
  }

  exportConversation(id?: string): string {
    const messages = this.getHistory(id);
    return messages.map((m) => `[${m.role.toUpperCase()}] ${m.content}`).join("\n");
  }
}
