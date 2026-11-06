// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

// Resolve from $HOME rather than hardcoding /home/livings — that account no longer
// exists here, so every path built from it was a dead path and the sweep
// silently returned "CLI not found".
const CRYPTO_BOT = join(homedir(), "Projects", "crypto-bot");

export interface SweepOptions {
  dryRun?: boolean;
}

export async function triggerFaucetSweep(opts: SweepOptions = {}): Promise<string> {
  const cli = `${CRYPTO_BOT}/src/faucets/cli.ts`;
  if (!existsSync(cli)) {
    return "Faucet CLI not found";
  }
  return new Promise((resolve) => {
    const args = ["tsx", cli, "sweep"];
    if (opts.dryRun) args.push("--dry-run");
    const child = spawn("/usr/bin/env", args, { stdio: "pipe" });
    let out = "";
    child.stdout.on("data", (d) => { out += d.toString(); });
    child.stderr.on("data", (d) => { out += d.toString(); });
    child.on("close", (code) => resolve(out || `Sweep exited with code ${code}`));
  });
}

export async function triggerMiningHarness(opts: { start?: boolean; stop?: boolean } = {}): Promise<string> {
  const rig = `${CRYPTO_BOT}/src/mining/mining-rig.ts`;
  if (!existsSync(rig)) {
    return "Mining rig harness not found";
  }
  const action = opts.start ? "start" : opts.stop ? "stop" : "status";
  return new Promise((resolve) => {
    const child = spawn("/usr/bin/env", ["tsx", rig, action], { stdio: "pipe" });
    let out = "";
    child.stdout.on("data", (d) => { out += d.toString(); });
    child.stderr.on("data", (d) => { out += d.toString(); });
    child.on("close", (code) => resolve(out || `Mining harness exited with code ${code}`));
  });
}
