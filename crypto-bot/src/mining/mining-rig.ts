// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { spawn } from "node:child_process";
import { logger } from "../config/default.js";
import { loadConfig } from "../config/default.js";

export interface MiningRigConfig {
  enabled: boolean;
  algo: string;
  pool: string;
  wallet: string;
  threads: number;
  cpuAffinity: string;
  retryPauseSeconds: number;
  autoRestart: boolean;
  maxRetries: number;
  logPath: string;
}

export class MiningRigManager {
  private config: MiningRigConfig;
  private child: ReturnType<typeof spawn> | null = null;
  private retries = 0;
  private isRunning = false;

  constructor(config?: Partial<MiningRigConfig>) {
    const appConfig = loadConfig();
    this.config = {
      enabled: appConfig.mining?.enabled ?? false,
      algo: appConfig.mining?.algo || "sha256d",
      pool: appConfig.mining?.pool || "stratum+tcp://solo.ckpool.org:3333",
      wallet: appConfig.mining?.wallet || "",
      threads: Number(appConfig.mining?.threads || 4),
      cpuAffinity: appConfig.mining?.cpuAffinity || "0xF",
      retryPauseSeconds: Number(appConfig.mining?.retryPauseSeconds || 10),
      autoRestart: appConfig.mining?.autoRestart ?? true,
      maxRetries: Number(appConfig.mining?.maxRetries || 10),
      logPath: appConfig.mining?.logPath || "/tmp/crypto-bot-mining.log",
      ...config,
    };
  }

  get status(): "stopped" | "running" | "error" {
    if (!this.isRunning) return "stopped";
    if (!this.child) return "error";
    return "running";
  }

  async start(): Promise<void> {
    if (this.isRunning) {
      logger.warn("Mining rig already running");
      return;
    }
    if (!this.config.enabled) {
      logger.warn("Mining disabled in config");
      return;
    }
    if (!this.config.wallet) {
      throw new Error("Mining wallet not configured");
    }

    await this.spawnMiner();
  }

  async stop(): Promise<void> {
    if (this.child) {
      this.child.kill("SIGTERM");
      this.child = null;
    }
    this.isRunning = false;
    logger.info("Mining rig stopped");
  }

  private async spawnMiner(): Promise<void> {
    const args = [
      "--algo=" + this.config.algo,
      "--url=" + this.config.pool,
      "--user=" + this.config.wallet,
      "--pass=x",
      "--threads=" + String(this.config.threads),
      "--retry-pause=" + String(this.config.retryPauseSeconds),
      "--cpu-affinity=" + this.config.cpuAffinity,
    ];

    logger.info("Starting mining rig", { args });

    const child = spawn("/usr/bin/cpuminer", args, {
      stdio: ["ignore", "pipe", "pipe"],
    });

    this.child = child;
    this.isRunning = true;
    this.retries = 0;

    child.stdout.on("data", (data) => {
      const line = data.toString();
      logger.info("[miner] " + line.trim());
    });

    child.stderr.on("data", (data) => {
      const line = data.toString();
      logger.warn("[miner] " + line.trim());
    });

    child.on("exit", (code, signal) => {
      this.isRunning = false;
      this.child = null;
      const reason = signal ? `signal=${signal}` : `code=${code}`;
      logger.warn(`Mining rig exited: ${reason}`);

      if (this.config.autoRestart && this.retries < this.config.maxRetries) {
        this.retries += 1;
        logger.info(`Restarting mining rig, attempt ${this.retries}/${this.config.maxRetries}`);
        setTimeout(() => this.spawnMiner(), this.config.retryPauseSeconds * 1000);
      }
    });
  }
}
