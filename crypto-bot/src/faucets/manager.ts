// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { chromium, Browser, BrowserContext } from "playwright";
import { FaucetRegistry } from "./base-faucet.js";
import { logger } from "../config/default.js";
import { loadConfig } from "../config/default.js";

// Import faucet implementations to register them
import "./freebitco.js";
import "./cointiply.js";

export interface FaucetManagerConfig {
  enabledFaucets: string[];
  headless: boolean;
  autoClaimIntervalMinutes: number;
  sweepThresholdUsd: number;
  maxConcurrentFaucets: number;
}

export class FaucetManager {
  private browser: Browser | null = null;
  private config: FaucetManagerConfig;
  private isRunning = false;
  private sweepInterval: NodeJS.Timeout | null = null;

  constructor(config: Partial<FaucetManagerConfig> = {}) {
    const appConfig = loadConfig();
    this.config = {
      enabledFaucets: appConfig.faucets?.enabledFaucets || ["freebitco", "cointiply"],
      headless: appConfig.faucets?.headless ?? true,
      autoClaimIntervalMinutes: appConfig.faucets?.autoClaimIntervalMinutes || 60,
      sweepThresholdUsd: appConfig.faucets?.sweepThresholdUsd || 1,
      maxConcurrentFaucets: appConfig.faucets?.maxConcurrentFaucets || 3,
      ...config,
    };
  }

  async initialize(): Promise<void> {
    logger.info("Initializing Faucet Manager...");
    
    this.browser = await chromium.launch({
      headless: this.config.headless,
      args: [
        "--no-sandbox",
        "--disable-setuid-sandbox",
        "--disable-blink-features=AutomationControlled",
        "--disable-web-security",
        "--disable-features=IsolateOrigins,site-per-process",
        "--window-size=1366,768",
      ],
    });

    const faucets = FaucetRegistry.getAll();
    const enabledFaucets = faucets.filter(f => 
      this.config.enabledFaucets.includes(f.getConfig().id)
    );

    for (const faucet of enabledFaucets) {
      try {
        await faucet.initialize(this.browser);
        if (faucet.getConfig().requiresLogin) {
          try {
            const loggedIn = await faucet.login();
            if (!loggedIn) {
              logger.warn(`[${faucet.getConfig().name}] Login failed, will retry during claim cycle`);
            }
          } catch (err: any) {
            logger.warn(`[${faucet.getConfig().name}] Login error: ${err.message}, will retry`);
          }
        }
        logger.info(`[${faucet.getConfig().name}] Ready`);
      } catch (err: any) {
        logger.error(`[${faucet.getConfig().name}] Initialization failed: ${err.message}`);
      }
    }

    logger.info(`Faucet Manager initialized with ${enabledFaucets.length} faucets`);
  }

  async start(): Promise<void> {
    if (this.isRunning) return;
    this.isRunning = true;

    const faucets = FaucetRegistry.getAll()
      .filter(f => this.config.enabledFaucets.includes(f.getConfig().id));

    for (const faucet of faucets) {
      await faucet.startAutoClaim(this.config.autoClaimIntervalMinutes);
    }

    this.sweepInterval = setInterval(
      () => this.sweepAllProfits(),
      15 * 60 * 1000
    );

    logger.info("Faucet Manager started - auto-claim and sweep active");
  }

  async stop(): Promise<void> {
    if (!this.isRunning) return;
    this.isRunning = false;

    const faucets = FaucetRegistry.getAll();
    for (const faucet of faucets) {
      await faucet.stopAutoClaim();
    }

    if (this.sweepInterval) {
      clearInterval(this.sweepInterval);
      this.sweepInterval = null;
    }

    if (this.browser) {
      await this.browser.close();
      this.browser = null;
    }

    logger.info("Faucet Manager stopped");
  }

  async sweepAllProfits(): Promise<void> {
    logger.info("Running profit sweep cycle...");
    
    const faucets = FaucetRegistry.getAll()
      .filter(f => this.config.enabledFaucets.includes(f.getConfig().id));

    for (const faucet of faucets) {
      try {
        const balances = await faucet.getBalance();
        for (const balance of balances) {
          if (balance.balance >= (balance.minWithdrawal || 0)) {
            const sweepAmount = balance.balance - (balance.withdrawalFee || 0);
            if (sweepAmount > 0) {
              await faucet.sweepToCoinbase(balance.currency, sweepAmount);
            }
          }
        }
      } catch (err: any) {
        logger.error(`[${faucet.getConfig().name}] Sweep failed: ${err.message}`);
      }
    }
  }

  async claimOnce(faucetId: string): Promise<void> {
    const faucet = FaucetRegistry.get(faucetId);
    if (!faucet) {
      throw new Error(`Faucet not found: ${faucetId}`);
    }
    const result = await faucet.claim();
    logger.info(`[${faucet.getConfig().name}] Manual claim: ${JSON.stringify(result)}`);
  }

  async getAllBalances(): Promise<Record<string, any>> {
    const result: Record<string, any> = {};
    const faucets = FaucetRegistry.getAll()
      .filter(f => this.config.enabledFaucets.includes(f.getConfig().id));

    for (const faucet of faucets) {
      try {
        result[faucet.getConfig().id] = await faucet.getBalance();
      } catch (err: any) {
        result[faucet.getConfig().id] = { error: err.message };
      }
    }
    return result;
  }

  getStatus(): { running: boolean; faucets: string[] } {
    return {
      running: this.isRunning,
      faucets: this.config.enabledFaucets,
    };
  }
}

export const faucetManager = new FaucetManager();