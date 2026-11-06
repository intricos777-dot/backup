// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import fetch from 'node-fetch';
import { logger } from './config/default.js';

async function syncStatusToLia() {
  try {
    // Fetch current bot status
    const response = await fetch('http://localhost:4123/status');
    const status = await response.json();
    
    // Forward to lia-cli for skill creation
    const forwardResponse = await fetch('http://localhost:4123/agent-message', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        role: "system",
        content: `Crypto-Bot Status Update: Portfolio value: $${status.totalUsdValue.toFixed(2)}, ${status.available.length} available assets, ${status.staked.length} staked assets`,
        source: "crypto-bot-sync"
      })
    });
    
    if (forwardResponse.ok) {
      logger.info("Status synchronized to Lia skill bridge");
    }
  } catch (err) {
    logger.error(`Failed to sync status: ${err.message}`);
  }
}

// Run sync every 30 seconds
const intervalMs = 30000;
logger.info(`Starting crypto-bot sync to Lia skill bridge: ${intervalMs}ms interval`);

// Initial sync
syncStatusToLia();
setInterval(syncStatusToLia, intervalMs);
