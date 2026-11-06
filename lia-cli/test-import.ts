// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { loadConfig, Config } from "./config.js";

const config = loadConfig();
console.log(typeof config, config.dataDir);

const c: Config = config;
console.log(c.model);
