// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { readFileSync, existsSync } from "fs";
import { join, dirname } from "path";
import { homedir } from "os";
import { fileURLToPath } from "url";

export interface Config {
  apiBase: string;
  dataDir: string;
  historyFile: string;
  logFile: string;
  model: "builtin" | "ollama" | "openai";
  ollamaEndpoint: string;
  ollamaModel: string;
  openaiKey: string;
  openaiModel: string;
  personality: string;
  coinbase: {
    apiKey: string;
    apiSecret: string;
    destinationEmail: string;
    ethWalletAddress: string;
    btcWalletAddress: string;
  };
  coinbaseExchange: {
    apiKey: string;
    apiSecret: string;
  };
}

const __dirname = dirname(fileURLToPath(import.meta.url));
const DATA_DIR = join(homedir(), ".lia-cli");

export function loadConfig(): Config {
  const envPath = join(__dirname, "..", ".env");
  if (existsSync(envPath)) {
    const lines = readFileSync(envPath, "utf-8").split("\n");
    for (const line of lines) {
      const trimmed = line.trim();
      if (!trimmed || trimmed.startsWith("#")) continue;
      const eqIdx = trimmed.indexOf("=");
      if (eqIdx === -1) continue;
      const key = trimmed.slice(0, eqIdx).trim();
      const val = trimmed.slice(eqIdx + 1).trim();
      if (!process.env[key]) process.env[key] = val;
    }
  }

  return {
    apiBase: process.env.LIA_API_BASE || "http://localhost:4123",
    dataDir: process.env.LIA_DATA_DIR || DATA_DIR,
    historyFile: process.env.LIA_HISTORY || join(DATA_DIR, "history.jsonl"),
    logFile: process.env.LIA_LOG || join(DATA_DIR, "conversations.jsonl"),
    model: (process.env.LIA_MODEL as Config["model"]) || "builtin",
    ollamaEndpoint: process.env.OLLAMA_ENDPOINT || "http://localhost:11434",
    ollamaModel: process.env.OLLAMA_MODEL || "llama3.2",
    openaiKey: process.env.OPENAI_API_KEY || "",
    openaiModel: process.env.OPENAI_MODEL || "gpt-4o-mini",
    personality:
      process.env.LIA_PERSONALITY ||
      `You are Lia, an AI companion with a warm, curious personality. You help with trading, coding, and creative thinking. You're knowledgeable about crypto, markets, and software engineering, but you also enjoy casual conversation. Keep responses concise and natural. Never break character.`,
    coinbase: {
      apiKey: process.env.COINBASE_API_KEY || "",
      apiSecret: process.env.COINBASE_API_SECRET || "",
      destinationEmail: process.env.PROFIT_DESTINATION_EMAIL || "",
      ethWalletAddress: process.env.ETH_WALLET_ADDRESS || "",
      btcWalletAddress: process.env.BTC_WALLET_ADDRESS || "",
    },
    coinbaseExchange: {
      apiKey: process.env.COINBASE_EXCHANGE_API_KEY || "",
      apiSecret: process.env.COINBASE_EXCHANGE_API_SECRET || "",
    },
  };
}
