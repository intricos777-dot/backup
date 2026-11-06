// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { faucetManager } from "./manager.js";
import { credentialStore } from "../credentials/encrypted-store.js";
import { logger, loadConfig } from "../config/default.js";

async function main() {
  const args = process.argv.slice(2);
  const command = args[0] || "start";

  logger.info("=== Faucet Automation CLI ===");

  try {
    switch (command) {
      case "start": {
        await faucetManager.initialize();
        await faucetManager.start();
        logger.info("Faucet automation running. Press Ctrl+C to stop.");
        
        process.on("SIGINT", async () => {
          logger.info("Shutting down...");
          await faucetManager.stop();
          process.exit(0);
        });
        break;
      }

      case "stop": {
        await faucetManager.stop();
        break;
      }

      case "status": {
        const status = faucetManager.getStatus();
        console.log(JSON.stringify(status, null, 2));
        break;
      }

      case "balances": {
        await faucetManager.initialize();
        const balances = await faucetManager.getAllBalances();
        console.log(JSON.stringify(balances, null, 2));
        await faucetManager.stop();
        break;
      }

      case "claim": {
        const faucetId = args[1];
        if (!faucetId) {
          console.error("Usage: faucet claim <faucet-id>");
          process.exit(1);
        }
        await faucetManager.initialize();
        await faucetManager.claimOnce(faucetId);
        await faucetManager.stop();
        break;
      }

      case "sweep": {
        await faucetManager.initialize();
        // Access private method via type assertion
        await (faucetManager as any).sweepAllProfits();
        await faucetManager.stop();
        break;
      }

      case "init-credentials": {
        const faucetId = args[1];
        const email = args[2];
        const password = args[3];
        
        if (!faucetId || !email || !password) {
          console.error("Usage: faucet init-credentials <faucet-id> <email> <password>");
          process.exit(1);
        }
        
        await credentialStore.set({
          faucetId,
          email,
          password,
          updatedAt: Date.now(),
        });
        console.log(`Credentials stored for ${faucetId}`);
        break;
      }

      default: {
        console.log(`
Faucet Automation CLI

Usage:
  faucet start              Start auto-claim on all enabled faucets
  faucet stop               Stop all faucet automation
  faucet status             Show running status
  faucet balances           Check balances on all faucets
  faucet claim <id>         Manual claim on specific faucet
  faucet sweep              Force sweep all profits to Coinbase
  faucet init-credentials <id> <email> <password>  Store encrypted credentials

Enabled faucets: ${loadConfig().faucets.enabledFaucets.join(", ")}
        `);
        break;
      }
    }
  } catch (err: any) {
    logger.error(`Fatal error: ${err.message}`);
    process.exit(1);
  }
}

main();