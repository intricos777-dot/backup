// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { Page, Browser, BrowserContext } from "playwright";
import { logger } from "../config/default.js";
import { credentialStore, FaucetCredential } from "../credentials/encrypted-store.js";

export interface FaucetConfig {
  id: string;
  name: string;
  url: string;
  claimIntervalMinutes: number;
  minClaimAmount?: number;
  maxClaimAmount?: number;
  currencies: string[];
  requiresLogin: boolean;
  supports2FA: boolean;
  captchaType?: "recaptcha" | "hcaptcha" | "turnstile" | "image" | "none";
  loginUrl?: string;
  claimSelector?: string;
  balanceSelector?: string;
}

export interface ClaimResult {
  success: boolean;
  amount?: number;
  currency?: string;
  txid?: string;
  error?: string;
  nextClaimAt?: Date;
  balance?: number;
}

export interface FaucetBalance {
  currency: string;
  balance: number;
  minWithdrawal?: number;
  withdrawalFee?: number;
}

export abstract class BaseFaucet {
  protected config: FaucetConfig;
  protected browser: Browser | null = null;
  protected context: BrowserContext | null = null;
  protected page: Page | null = null;
  protected credential: FaucetCredential | null = null;
  protected lastClaimTime: Map<string, Date> = new Map();
  protected isRunning = false;
  protected claimInterval: NodeJS.Timeout | null = null;

  constructor(config: FaucetConfig) {
    this.config = config;
  }

  async initialize(browser: Browser): Promise<void> {
    this.browser = browser;
    this.context = await browser.newContext({
      userAgent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
      viewport: { width: 1366, height: 768 },
      locale: "en-US",
      timezoneId: "America/New_York",
      permissions: [],
    });
    this.page = await this.context.newPage();
    
    this.credential = await credentialStore.get(this.config.id);
    if (this.config.requiresLogin && !this.credential) {
      throw new Error(`No credentials found for faucet ${this.config.id}`);
    }

    await this.setupPage();
    logger.info(`Initialized faucet: ${this.config.name}`);
  }

  protected async setupPage(): Promise<void> {
    if (!this.page) throw new Error("Page not initialized");
    
    await this.page.addInitScript(() => {
      Object.defineProperty(navigator, "webdriver", { get: () => undefined });
      (window as any).chrome = { runtime: {} };
      const originalQuery = navigator.permissions.query.bind(navigator.permissions);
      navigator.permissions.query = (p: any) => p.name === "notifications"
        ? Promise.resolve({ state: "denied" } as PermissionStatus)
        : originalQuery(p);
    });

    this.page.on("pageerror", () => {});
  }

  abstract login(): Promise<boolean>;
  abstract claim(): Promise<ClaimResult>;
  abstract getBalance(): Promise<FaucetBalance[]>;
  abstract canClaim(currency: string): Promise<boolean>;
  abstract getNextClaimTime(currency: string): Promise<Date | null>;

  async startAutoClaim(intervalMinutes?: number): Promise<void> {
    if (this.isRunning) return;
    this.isRunning = true;
    const interval = intervalMinutes || this.config.claimIntervalMinutes;
    
    logger.info(`Starting auto-claim for ${this.config.name} every ${interval} minutes`);
    
    await this.claimCycle();
    this.claimInterval = setInterval(() => this.claimCycle(), interval * 60 * 1000);
  }

  async stopAutoClaim(): Promise<void> {
    if (this.claimInterval) {
      clearInterval(this.claimInterval);
      this.claimInterval = null;
    }
    this.isRunning = false;
    logger.info(`Stopped auto-claim for ${this.config.name}`);
  }

  private async claimCycle(): Promise<void> {
    try {
      for (const currency of this.config.currencies) {
        const canClaim = await this.canClaim(currency);
        if (!canClaim) {
          const nextClaim = await this.getNextClaimTime(currency);
          if (nextClaim) {
            logger.debug(`[${this.config.name}] ${currency}: Next claim at ${nextClaim.toISOString()}`);
          }
          continue;
        }

        const result = await this.claim();
        if (result.success) {
          logger.info(`[${this.config.name}] Claimed ${result.amount} ${result.currency}`);
          this.lastClaimTime.set(currency, new Date());
          
          await this.sweepIfNeeded(currency);
        } else {
          logger.warn(`[${this.config.name}] Claim failed: ${result.error}`);
        }
      }
    } catch (err: any) {
      logger.error(`[${this.config.name}] Claim cycle error: ${err.message}`);
    }
  }

  protected abstract sweepIfNeeded(currency: string): Promise<void>;

  async sweepToCoinbase(currency: string, amount: number): Promise<boolean> {
    try {
      const { CoinbaseSink } = await import("../sinks/coinbase.js");
      const { loadConfig } = await import("../config/default.js");
      
      const config = loadConfig();
      const sink = new CoinbaseSink(config.coinbase, config.faucets.swapTarget);
      await sink.init();
      
      await sink.sendProfit(currency, amount);
      logger.info(`[${this.config.name}] Swept ${amount} ${currency} → LTC on Coinbase`);
      return true;
    } catch (err: any) {
      logger.error(`[${this.config.name}] Sweep to Coinbase failed: ${err.message}`);
      return false;
    }
  }

  async close(): Promise<void> {
    await this.stopAutoClaim();
    if (this.context) await this.context.close();
    this.browser = null;
    this.context = null;
    this.page = null;
  }

  protected async waitForSelector(selector: string, timeout = 10000, requireVisible = true): Promise<boolean> {
    if (!this.page) return false;
    try {
      await this.page.waitForSelector(selector, { timeout, state: requireVisible ? "visible" : "attached" });
      return true;
    } catch {
      return false;
    }
  }

  protected async safeClick(selector: string, timeout = 5000): Promise<boolean> {
    if (!this.page) return false;
    try {
      await this.page.click(selector, { timeout });
      return true;
    } catch {
      return false;
    }
  }

  protected async safeFill(selector: string, value: string, timeout = 5000): Promise<boolean> {
    if (!this.page) return false;
    try {
      await this.page.fill(selector, value, { timeout });
      return true;
    } catch {
      return false;
    }
  }

  protected async solveCaptcha(): Promise<boolean> {
    if (!this.page || !this.config.captchaType || this.config.captchaType === "none") return true;
    
    logger.warn(`[${this.config.name}] CAPTCHA detected (${this.config.captchaType}) - manual intervention needed`);
    return false;
  }

  getConfig(): FaucetConfig {
    return { ...this.config };
  }

  isLoggedIn(): boolean {
    return !!this.credential;
  }
}

export class FaucetRegistry {
  private static faucets: Map<string, BaseFaucet> = new Map();

  static register(faucet: BaseFaucet): void {
    this.faucets.set(faucet.getConfig().id, faucet);
  }

  static get(id: string): BaseFaucet | undefined {
    return this.faucets.get(id);
  }

  static getAll(): BaseFaucet[] {
    return Array.from(this.faucets.values());
  }

  static getByCurrency(currency: string): BaseFaucet[] {
    return this.getAll().filter(f => f.getConfig().currencies.includes(currency.toUpperCase()));
  }
}