#!/usr/bin/env tsx
// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { Command } from "commander";
import { spawn } from "node:child_process";
import { existsSync } from "node:fs";

const program = new Command();

program
  .name("coinbase-agent")
  .description("Hermes/Lia Coinbase CDP wrapper")
  .version("1.0.0");

program
  .command("status")
  .description("Check Coinbase CLI and env status")
  .action(() => {
    const env = process.env;
    console.log("=== Coinbase Agent Status ===");
    console.log("coinbase_cli:", existsSync("/usr/local/bin/coinbase") ? "installed" : "missing");
    console.log("live_env:", env.CDP_API_KEY_NAME || env.EXCHANGE_API_KEY ? "configured" : "missing");
    console.log("mining_enabled:", env.MINING_ENABLED || "false");
    console.log("faucet_target:", env.FAUCETS_SWAP_TARGET || "LTC");
    console.log("destination:", env.PROFIT_DESTINATION_EMAIL || "");
  });

program
  .command("mine")
  .description("Manage local mining rig harness")
  .option("--start", "start mining")
  .option("--stop", "stop mining")
  .action((opts) => {
    if (opts.start) {
      console.log("Starting mining rig via crypto-bot harness...");
      spawn("/usr/bin/env", ["tsx", "/home/livings/Projects/crypto-bot/src/mining/mining-rig.ts"], {
        detached: true,
        stdio: "ignore",
      }).unref();
      console.log("Mining rig started.");
    } else if (opts.stop) {
      console.log("Stopping mining rig...");
      process.kill(-1, "SIGTERM");
    } else {
      console.log("Use --start or --stop");
    }
  });

program
  .command("sweep")
  .description("Trigger faucet sweep into configured sink")
  .action(() => {
    console.log("Triggering faucet sweep via crypto-bot faucet manager...");
    spawn("/usr/bin/env", ["tsx", "/home/livings/Projects/crypto-bot/src/faucets/cli.ts", "sweep"], {
      stdio: "inherit",
    }).on("exit", (code) => {
      console.log("Sweep finished with code", code);
    });
  });

program
  .command("exchange")
  .description("Proxy to local exchange CLI")
  .allowUnknownOption(true)
  .action((...args) => {
    const rest = (args[args.length - 1] as string[]) || [];
    const child = spawn("/usr/local/bin/coinbase", rest, {
      stdio: "inherit",
    });
    child.on("exit", (code) => process.exit(code ?? 0));
  });

program.parseAsync();
