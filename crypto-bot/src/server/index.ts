// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { startServer } from './api.js';

const isMain = process.argv[1]?.includes('index.ts') || process.argv[1]?.includes('index.mjs');
if (isMain) {
  const port = Number(process.env.PORT || 4123);
  startServer(port).catch((err) => {
    console.error(err);
    process.exit(1);
  });
}
