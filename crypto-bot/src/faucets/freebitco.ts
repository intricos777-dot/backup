// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { Page } from "playwright";
import { BaseFaucet, FaucetConfig, ClaimResult, FaucetBalance } from "./base-faucet.js";
import { FaucetRegistry } from "./base-faucet.js";
import { logger } from "../config/default.js";

const FREEBITCO_CONFIG: FaucetConfig = {
  id: "freebitco",
  name: "FreeBitco.in",
  url: "https://freebitco.in",
  claimIntervalMinutes: 60,
  minClaimAmount: 0.00000001,
  maxClaimAmount: 0.0001,
  currencies: ["BTC"],
  requiresLogin: true,
  supports2FA: true,
  captchaType: "recaptcha",
  loginUrl: "https://freebitco.in/login",
  claimSelector: "#free_play_form_button",
  balanceSelector: "#balance_small",
};

export class FreeBitcoFaucet extends BaseFaucet {
  constructor() {
    super(FREEBITCO_CONFIG);
    FaucetRegistry.register(this);
  }

  async login(): Promise<boolean> {
    if (!this.page || !this.credential) return false;

    for (let attempt = 1; attempt <= 2; attempt++) {
      try {
        await this.page.goto("https://freebitco.in", { waitUntil: "domcontentloaded", timeout: 30000 });
        await this.page.waitForTimeout(3000);

        const loginBtn = await this.waitForSelector(".login_menu_button", 15000, true);
        if (loginBtn) {
          await this.safeClick(".login_menu_button");
          await this.page.waitForTimeout(2000);
        }

        const formReady = await this.waitForSelector("#login_form_btc_address", 10000, false);
        if (!formReady) {
          if (attempt < 3) { logger.warn(`[FreeBitco.in] Login form not ready, retry ${attempt}/3`);
            await this.page.waitForTimeout(5000);
            continue; }
          return false;
        }

        await this.safeFill("#login_form_btc_address", this.credential.email);
        await this.safeFill("#login_form_password", this.credential.password || "");

        if (this.credential.twoFactorSecret) {
          await this.handle2FA();
        }

        await this.safeClick("#login_button");
        await this.page.waitForTimeout(5000);

        const loggedIn = await this.waitForSelector("#logout_link, .user-menu, .user-balance", 15000, true);
        if (loggedIn) {
          logger.info("[FreeBitco.in] Login successful");
          return true;
        }
      } catch (err: any) {
        logger.warn(`[FreeBitco.in] Login attempt ${attempt}/3 failed: ${err.message}`);
        if (attempt < 3) await this.page.waitForTimeout(5000);
      }
    }
    return false;
  }

  private async handle2FA(): Promise<void> {
    if (!this.page || !this.credential?.twoFactorSecret) return;
    // TOTP implementation would go here
    // For now, pause for manual 2FA entry
    logger.warn("[FreeBitco.in] 2FA required - manual entry needed");
    await this.page.waitForSelector("#login_form_2fa", { state: "visible", timeout: 60000 });
  }

  async claim(): Promise<ClaimResult> {
    if (!this.page) return { success: false, error: "Page not initialized" };

    try {
      await this.page.goto(this.config.url, { waitUntil: "load", timeout: 20000 });
      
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
      
      const balanceText = await this.getBalanceText();
      const amount = this.parseClaimAmountText(balanceText);
      
      return {
        success: true,
        amount,
        currency: "BTC",
        nextClaimAt: new Date(Date.now() + 60 * 60 * 1000),
        balance: await this.getCurrentBalance(),
      };
    } catch (err: any) {
      return { success: false, error: err.message };
    }
  }

  async getBalance(): Promise<FaucetBalance[]> {
    const balance = await this.getCurrentBalance();
    return [{
      currency: "BTC",
      balance,
      minWithdrawal: 0.0003,
      withdrawalFee: 0.00001,
    }];
  }

  async canClaim(currency: string): Promise<boolean> {
    if (!this.page) return false;
    
    try {
      await this.page.goto(this.config.url, { waitUntil: "load", timeout: 20000 });
      const button = await this.page.$(this.config.claimSelector!);
      if (!button) return false;
      
      const isDisabled = await button.getProperty("disabled");
      return !(await isDisabled.jsonValue());
    } catch {
      return false;
    }
  }

  async getNextClaimTime(currency: string): Promise<Date | null> {
    if (!this.page) return null;
    
    try {
      const timerElement = await this.page.$("#free_play_form_button");
      if (!timerElement) return new Date(Date.now() + 60 * 60 * 1000);
      
      const text = await timerElement.textContent();
      if (text && text.includes(":")) {
        const parts = text.match(/(\d+):(\d+):(\d+)/);
        if (parts) {
          const hours = parseInt(parts[1]);
          const minutes = parseInt(parts[2]);
          const seconds = parseInt(parts[3]);
          return new Date(Date.now() + (hours * 3600 + minutes * 60 + seconds) * 1000);
        }
      }
      return new Date(Date.now() + 60 * 60 * 1000);
    } catch {
      return new Date(Date.now() + 60 * 60 * 1000);
    }
  }

  private async getBalanceText(): Promise<string> {
    if (!this.page) return "0";
    try {
      const element = await this.page.$(this.config.balanceSelector!);
      return await element?.textContent() || "0";
    } catch {
      return "0";
    }
  }

  private async getCurrentBalance(): Promise<number> {
    const text = await this.getBalanceText();
    return parseFloat(text.replace(/,/g, "")) || 0;
  }

  private parseClaimAmountText(text: string): number {
    // FreeBitco.in shows balance, not claim amount directly
    // Would need to track previous balance
    return 0;
  }

  protected async sweepIfNeeded(currency: string): Promise<void> {
    const balances = await this.getBalance();
    const btcBalance = balances.find(b => b.currency === currency);
    
    if (btcBalance && btcBalance.balance >= (btcBalance.minWithdrawal || 0.0003)) {
      const sweepAmount = btcBalance.balance - (btcBalance.withdrawalFee || 0);
      if (sweepAmount > 0) {
        await this.sweepToCoinbase("BTC", sweepAmount);
      }
    }
  }
}

export const freebitcoFaucet = new FreeBitcoFaucet();