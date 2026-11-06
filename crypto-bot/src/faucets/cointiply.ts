// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { Page } from "playwright";
import { BaseFaucet, FaucetConfig, ClaimResult, FaucetBalance } from "./base-faucet.js";
import { FaucetRegistry } from "./base-faucet.js";
import { logger } from "../config/default.js";

const COINTIPLY_CONFIG: FaucetConfig = {
  id: "cointiply",
  name: "Cointiply",
  url: "https://cointiply.com",
  claimIntervalMinutes: 60,
  minClaimAmount: 1,
  maxClaimAmount: 100000,
  currencies: ["BTC", "DOGE", "DASH", "LTC"],
  requiresLogin: true,
  supports2FA: true,
  captchaType: "hcaptcha",
  loginUrl: "https://cointiply.com/login",
  claimSelector: ".claim-button",
  balanceSelector: ".user-balance",
};

export class CointiplyFaucet extends BaseFaucet {
  constructor() {
    super(COINTIPLY_CONFIG);
    FaucetRegistry.register(this);
  }

  async login(): Promise<boolean> {
    if (!this.page || !this.credential) return false;

    for (let attempt = 1; attempt <= 2; attempt++) {
      try {
        await this.page.goto(this.config.loginUrl!, { waitUntil: "domcontentloaded", timeout: 30000 });
        await this.page.waitForTimeout(5000);

        const formReady = await this.waitForSelector('input[name="username"], input[type="email"], input[type="text"]', 20000, true);
        if (!formReady) {
          if (attempt < 3) { logger.warn(`[Cointiply] Login form not ready, retry ${attempt}/3`);
            await this.page.waitForTimeout(5000);
            continue; }
          return false;
        }

        const inputs = await this.page!.$$('input[name="username"], input[name="email"], input[type="email"], input[type="text"]');
        if (inputs.length > 0) await inputs[0].fill(this.credential.email);

        const pwdInputs = await this.page!.$$('input[type="password"]');
        if (pwdInputs.length > 0) await pwdInputs[0].fill(this.credential.password || "");

        const submitBtn = await this.page!.$('button[type="submit"], input[type="submit"], .btn-primary, .login-button');
        if (submitBtn) await submitBtn.click();
        await this.page.waitForTimeout(5000);

        const loggedIn = await this.waitForSelector(".user-menu, .dashboard-content, .user-balance, .nav-user", 15000, true);
        if (loggedIn) {
          logger.info("[Cointiply] Login successful");
          return true;
        }
      } catch (err: any) {
        logger.warn(`[Cointiply] Login attempt ${attempt}/3 failed: ${err.message}`);
        if (attempt < 3) await this.page.waitForTimeout(5000);
      }
    }
    return false;
  }

  async claim(): Promise<ClaimResult> {
    if (!this.page) return { success: false, error: "Page not initialized" };

    try {
      await this.page.goto(`${this.config.url}/earn/faucet`, { waitUntil: "load", timeout: 20000 });
      
      const canClaim = await this.canClaim("BTC");
      if (!canClaim) {
        const nextClaim = await this.getNextClaimTime("BTC");
        return { success: false, error: "Not ready to claim", nextClaimAt: nextClaim || undefined };
      }

      const captchaSolved = await this.solveCaptcha();
      if (!captchaSolved) {
        return { success: false, error: "CAPTCHA not solved" };
      }

      const claimed = await this.safeClick(this.config.claimSelector!);
      if (!claimed) {
        return { success: false, error: "Claim button not found" };
      }

      await this.page.waitForTimeout(3000);
      
      const result = await this.extractClaimResult();
      return {
        success: true,
        amount: result.amount,
        currency: result.currency,
        nextClaimAt: new Date(Date.now() + 60 * 60 * 1000),
        balance: await this.getCurrentBalance("BTC"),
      };
    } catch (err: any) {
      return { success: false, error: err.message };
    }
  }

  private async extractClaimResult(): Promise<{ amount: number; currency: string }> {
    if (!this.page) return { amount: 0, currency: "BTC" };
    
    try {
      const resultElement = await this.page.$(".claim-result, .alert-success, .toast");
      if (resultElement) {
        const text = await resultElement.textContent();
        const match = text?.match(/([\d.]+)\s*(BTC|DOGE|DASH|LTC)/i);
        if (match) {
          return { amount: parseFloat(match[1]), currency: match[2].toUpperCase() };
        }
      }
    } catch {}
    return { amount: 0, currency: "BTC" };
  }

  async getBalance(): Promise<FaucetBalance[]> {
    if (!this.page) return [];
    
    try {
      await this.page.goto(`${this.config.url}/dashboard`, { waitUntil: "load", timeout: 20000 });
      const balances: FaucetBalance[] = [];
      
      for (const currency of this.config.currencies) {
        const balance = await this.getCurrentBalance(currency);
        if (balance > 0) {
          balances.push({
            currency,
            balance,
            minWithdrawal: this.getMinWithdrawal(currency),
            withdrawalFee: this.getWithdrawalFee(currency),
          });
        }
      }
      return balances;
    } catch {
      return [];
    }
  }

  private getMinWithdrawal(currency: string): number {
    const minimums: Record<string, number> = {
      BTC: 0.00035,
      DOGE: 100,
      DASH: 0.002,
      LTC: 0.001,
    };
    return minimums[currency] || 0;
  }

  private getWithdrawalFee(currency: string): number {
    const fees: Record<string, number> = {
      BTC: 0.00005,
      DOGE: 2,
      DASH: 0.0001,
      LTC: 0.0001,
    };
    return fees[currency] || 0;
  }

  async canClaim(currency: string): Promise<boolean> {
    if (!this.page) return false;
    
    try {
      await this.page.goto(`${this.config.url}/earn/faucet`, { waitUntil: "load", timeout: 20000 });
      const button = await this.page.$(this.config.claimSelector!);
      if (!button) return false;
      
      const isDisabled = await button.getProperty("disabled");
      return !(await isDisabled.jsonValue());
    } catch {
      return false;
    }
  }

  async getNextClaimTime(currency: string): Promise<Date | null> {
    if (!this.page) return new Date(Date.now() + 60 * 60 * 1000);
    
    try {
      const timerElement = await this.page.$(".faucet-timer, #countdown");
      if (timerElement) {
        const text = await timerElement.textContent();
        if (text) {
          const match = text.match(/(\d+):(\d+):(\d+)/);
          if (match) {
            const hours = parseInt(match[1]);
            const minutes = parseInt(match[2]);
            const seconds = parseInt(match[3]);
            return new Date(Date.now() + (hours * 3600 + minutes * 60 + seconds) * 1000);
          }
        }
      }
    } catch {}
    return new Date(Date.now() + 60 * 60 * 1000);
  }

  private async getCurrentBalance(currency: string): Promise<number> {
    if (!this.page) return 0;
    
    try {
      const selector = `.balance-${currency.toLowerCase()}, [data-currency="${currency}"]`;
      const element = await this.page.$(selector);
      if (element) {
        const text = await element.textContent();
        return parseFloat(text?.replace(/,/g, "") || "0");
      }
    } catch {}
    return 0;
  }

  protected async sweepIfNeeded(currency: string): Promise<void> {
    const balances = await this.getBalance();
    const currencyBalance = balances.find(b => b.currency === currency);
    
    if (currencyBalance && currencyBalance.balance >= (currencyBalance.minWithdrawal || 0)) {
      const sweepAmount = currencyBalance.balance - (currencyBalance.withdrawalFee || 0);
      if (sweepAmount > 0) {
        await this.sweepToCoinbase(currency, sweepAmount);
      }
    }
  }
}

export const cointiplyFaucet = new CointiplyFaucet();