// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { loadConfig } from "./src/config/default.js";

const config = loadConfig();
console.log('exchange:', config.bot.exchange);
console.log('tradingPairs:', config.bot.tradingPairs);