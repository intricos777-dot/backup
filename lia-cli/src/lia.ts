// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { Config } from "./config.js";
import { ChatMessage, ConversationStore } from "./store.js";
import { createMemoryBridge, LiaMemoryBridge, MemoryEntry } from "./memory-bridge.js";

const BUILTIN_RESPONSES: { pattern: RegExp; response: string }[] = [
  { pattern: /hello|hi|hey|yo/i, response: "Hey there! What's on your mind today?" },
  { pattern: /how are you|how('s| is) it going/i, response: "I'm doing great! Always happy to chat. What's up?" },
  { pattern: /help|what can you do/i, response: "I can help you with trading decisions, analyze market data, save skills from our conversations, check your bot status, or just chat. Try asking me about crypto, your portfolio, or what I know!" },
  { pattern: /balance|portfolio|holdings/i, response: "Want me to check your exchange balances? I can pull that from the bot API if the bridge is running." },
  { pattern: /trade|buy|sell/i, response: "I can help you think through trades. Tell me what pair you're looking at and your thesis." },
  { pattern: /skill|save|remember/i, response: "If you want to save this as a skill, I can send it to the bridge. Just say 'save this as <skill-name>'." },
  { pattern: /crypto|bitcoin|btc|eth/i, response: "Crypto markets are always moving. What's your interest — trading, investing, or the tech behind it?" },
  { pattern: /bye|goodbye|see you/i, response: "Take care! I'll be here when you need me. Chat soon!" },
];

const FALLBACKS = [
  "That's interesting! Tell me more about that.",
  "I see what you mean. What else is on your mind?",
  "Good question! I think it depends on the context — what are you trying to achieve?",
  "I'm still learning, but I love exploring ideas with you. Can you elaborate?",
  "That's a great point. Let me think about it from a different angle...",
];

export class LiaEngine {
  private config: Config;
  private store: ConversationStore;
  private memory: LiaMemoryBridge;
  private memoryPassphrase: string | null = null;

  constructor(config: Config, store: ConversationStore, memoryPassphrase?: string) {
    this.config = config;
    this.store = store;
    this.memory = createMemoryBridge(memoryPassphrase);
    this.memoryPassphrase = memoryPassphrase || null;
  }

  setMemoryPassphrase(passphrase: string): boolean {
    this.memoryPassphrase = passphrase;
    return this.memory.unlock(passphrase);
  }

  get memoryBridge(): LiaMemoryBridge {
    return this.memory;
  }

  async respond(userMessage: string): Promise<string> {
    const msg: ChatMessage = {
      role: "user",
      content: userMessage,
      timestamp: new Date().toISOString(),
    };
    this.store.addMessage(msg);

    // Store user message as memory (best-effort: chat must not fail when the
    // encrypted memory vault is locked — e.g. local-Ollama mode with no
    // passphrase set. Unlock via `lia unlock <passphrase>` to persist memory.)
    try {
      this.memory.remember(userMessage, {
        tags: ['conversation', 'user'],
        visibility: 'public'
      });
    } catch {
      /* memory vault locked — skip persistence, keep chatting */
    }

    const response = await this.generateResponse(userMessage);
    const reply: ChatMessage = {
      role: "lia",
      content: response,
      timestamp: new Date().toISOString(),
    };
    this.store.addMessage(reply);

    // Store Lia's response as memory (best-effort, see above)
    try {
      this.memory.remember(response, {
        tags: ['conversation', 'lia'],
        visibility: 'public'
      });
    } catch {
      /* memory vault locked — skip persistence, keep chatting */
    }

    return response;
  }

  // Memory commands
  remember(content: string, options: { tags?: string[]; visibility?: 'public' | 'hidden' | 'encrypted' } = {}): MemoryEntry {
    return this.memory.remember(content, options);
  }

  recall(id: string): MemoryEntry | null {
    return this.memory.recall(id);
  }

  searchMemories(query: string, includeHidden = false): MemoryEntry[] {
    return this.memory.search(query, { includeHidden });
  }

  getMemoryStats() {
    return this.memory.getStats();
  }

  listMemories(visibility?: 'public' | 'hidden' | 'encrypted'): MemoryEntry[] {
    return this.memory.list({ visibility });
  }

  forgetMemory(id: string): boolean {
    return this.memory.forget(id);
  }

  hideMemory(id: string): boolean {
    return this.memory.hide(id);
  }

  revealMemory(id: string): MemoryEntry | null {
    return this.memory.reveal(id);
  }

  encryptMemory(id: string): boolean {
    return this.memory.encrypt(id);
  }

  unlockHidden(passphrase: string): MemoryEntry[] {
    return this.memory.recallHidden(passphrase);
  }

  exportPublic(): string {
    return this.memory.exportPublic();
  }

  private async generateResponse(userMessage: string): Promise<string> {
    switch (this.config.model) {
      case "ollama":
        return this.ollamaResponse(userMessage);
      case "openai":
        return this.openaiResponse(userMessage);
      default:
        return this.builtinResponse(userMessage);
    }
  }

  private builtinResponse(message: string): string {
    for (const rule of BUILTIN_RESPONSES) {
      if (rule.pattern.test(message)) {
        return rule.response;
      }
    }
    return FALLBACKS[Math.floor(Math.random() * FALLBACKS.length)];
  }

  private async ollamaResponse(message: string): Promise<string> {
    try {
      const history = this.store.getHistory().slice(-10);
      const messages = [
        { role: "system", content: this.config.personality },
        ...history.map((m) => ({
          role: m.role === "lia" ? "assistant" : m.role,
          content: m.content,
        })),
      ];

      const res = await fetch(`${this.config.ollamaEndpoint}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: this.config.ollamaModel,
          messages,
          stream: false,
        }),
      });

      if (!res.ok) {
        const text = await res.text();
        return `[Ollama error ${res.status}] ${text.slice(0, 100)}`;
      }

      const data: any = await res.json();
      return data.message?.content || "No response from model.";
    } catch (err: any) {
      return `[Ollama unreachable] ${err.message}. Falling back to built-in mode.`;
    }
  }

  private async openaiResponse(message: string): Promise<string> {
    try {
      if (!this.config.openaiKey) {
        return "OpenAI key not configured. Set OPENAI_API_KEY in .env or use builtin mode.";
      }

      const history = this.store.getHistory().slice(-10);
      const messages = [
        { role: "system", content: this.config.personality },
        ...history.map((m) => ({
          role: m.role === "lia" ? "assistant" : m.role,
          content: m.content,
        })),
      ];

      const res = await fetch("https://api.openai.com/v1/chat/completions", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${this.config.openaiKey}`,
        },
        body: JSON.stringify({
          model: this.config.openaiModel,
          messages,
        }),
      });

      if (!res.ok) {
        const text = await res.text();
        return `[OpenAI error ${res.status}] ${text.slice(0, 100)}`;
      }

      const data: any = await res.json();
      return data.choices?.[0]?.message?.content || "No response.";
    } catch (err: any) {
      return `[OpenAI error] ${err.message}`;
    }
  }
}
