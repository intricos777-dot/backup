// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { CoinbaseConfig, logger } from "../config/default.js";

/**
 * Coinbase Profit Sink
 *
 * Routes trading profits to a Coinbase account via the Advanced Trade
 * brokerage API (coinbase-api SDK). The SDK ships no getDepositAddress /
 * withdraw helpers on CBAdvancedTradeClient, so the sink uses the raw
 * BaseRestClient verbs (postPrivate) against:
 *   POST /api/v3/brokerage/accounts/{uuid}/deposit_addresses
 *   POST /api/v3/brokerage/withdrawals/crypto
 */
export class CoinbaseSink {
  private config: CoinbaseConfig;
  private client: any;
  private swapTarget: string;

  constructor(config: CoinbaseConfig, swapTarget?: string) {
    this.config = config;
    this.swapTarget = swapTarget || "";
  }

  async init(): Promise<void> {
    const { CBAdvancedTradeClient } = await import("coinbase-api");
    this.client = new CBAdvancedTradeClient({
      apiKey: this.config.apiKey,
      apiSecret: this.config.apiSecret,
    });
    logger.info("Coinbase sink initialized");
  }

  /**
   * Send profit to the configured Coinbase destination.
   * If swapTarget is set and asset differs, converts to swapTarget first.
   */
  async sendProfit(
    asset: string,
    amount: number,
  ): Promise<{ txid: string; asset: string; amount: number }> {
    try {
      let sendAsset = asset;
      let sendAmount = amount;

      if (this.swapTarget && asset !== this.swapTarget) {
        try {
          const converted = await this.convertToAsset(asset, amount, this.swapTarget);
          sendAsset = converted.toAsset;
          sendAmount = converted.toAmount;
          logger.info(`Converted ${amount} ${asset} → ${sendAmount} ${sendAsset}`);
        } catch (e: any) {
          logger.warn(`Convert ${asset}→${this.swapTarget} failed: ${e.message?.slice(0, 200)}, stacking as ${asset}`);
          sendAsset = asset;
          sendAmount = amount;
        }
      }

      // Swap target reached — stack in Coinbase vault, no sweep needed
      if (sendAsset === this.swapTarget) {
        logger.info(`Stacking ${sendAmount} ${sendAsset} in Coinbase vault (no sweep)`);
        return { txid: "stack", asset: sendAsset, amount: sendAmount };
      }

      if (this.config.destinationEmail) {
        return await this.sendToEmail(sendAsset, sendAmount);
      }
      return await this.sendToWallet(sendAsset, sendAmount);
    } catch (err: any) {
      logger.error(`Coinbase send failed: ${err.message}`);
      throw err;
    }
  }

  /**
   * Convert an asset to a target asset on Coinbase Advanced Trade.
   */
  async convertToAsset(
    fromAsset: string,
    fromAmount: number,
    toAsset: string,
  ): Promise<{ fromAsset: string; fromAmount: number; toAsset: string; toAmount: number; tradeId: string }> {
    try {
      const quote = await this.client.submitConvertQuote({
        from_account: fromAsset,
        to_asset: toAsset,
        amount: fromAmount.toString(),
      });

      if (!quote.trade_id) {
        throw new Error(`Convert quote failed: ${JSON.stringify(quote)}`);
      }

      const trade = await this.client.commitConvertTrade({ trade_id: quote.trade_id });

      return {
        fromAsset,
        fromAmount,
        toAsset,
        toAmount: Number(trade.converted_to?.amount || 0),
        tradeId: quote.trade_id,
      };
    } catch (err: any) {
      logger.error(`Convert failed ${fromAsset}→${toAsset}: ${err.message}`);
      throw err;
    }
  }

  private async sendToEmail(
    asset: string,
    amount: number,
  ): Promise<{ txid: string; asset: string; amount: number }> {
    logger.info(
      `Routing ${amount} ${asset} to ${this.config.destinationEmail}`,
    );
    return this.sendToWallet(asset, amount);
  }

  private async sendToWallet(
    asset: string,
    amount: number,
  ): Promise<{ txid: string; asset: string; amount: number }> {
    let address: string;
    if (asset === "ETH" && this.config.ethWalletAddress) {
      address = this.config.ethWalletAddress;
    } else if (asset === "BTC" && this.config.btcWalletAddress) {
      address = this.config.btcWalletAddress;
    } else {
      address = await this.getDepositAddress(asset);
    }

    // POST /api/v3/brokerage/withdrawals/crypto
    const tx = await this.client.postPrivate(
      "/api/v3/brokerage/withdrawals/crypto",
      {
        amount: amount.toString(),
        asset,
        address,
        network: this.getNetwork(asset),
      },
    );

    const txid: string = tx?.id ?? tx?.txid ?? tx?.txId ?? "";
    logger.info(`Sent ${amount} ${asset} to ${asset === "ETH" ? "provided ETH wallet" : "Coinbase wallet"}: ${txid}`);
    return { txid, asset, amount };
  }

  /**
   * Resolve a Coinbase Advanced Trade deposit address for the account
   * holding `asset`. The account (per-currency wallet) uuid comes from the
   * brokerage accounts list; the deposit address is minted with empty body.
   */
  private async getDepositAddress(asset: string): Promise<string> {
    const accounts = await this.client.getAccounts();
    const list: any[] = this.normalizeAccounts(accounts);
    const acct = list.find(
      (a: any) => (a?.currency ?? a?.asset) === asset,
    );
    if (!acct?.uuid) {
      throw new Error(`No Advanced Trade account found for ${asset}`);
    }
    const res = await this.client.postPrivate(
      `/api/v3/brokerage/accounts/${acct.uuid}/deposit_addresses`,
    );
    const address: string = res?.address ?? res?.data?.address ?? "";
    if (!address) {
      throw new Error(`No deposit address returned for ${asset}`);
    }
    return address;
  }

  /** getAccounts() may return an array or a {body|data|accounts} envelope. */
  private normalizeAccounts(accounts: any): any[] {
    if (Array.isArray(accounts)) return accounts;
    return accounts?.body ?? accounts?.data ?? accounts?.accounts ?? [];
  }

  private getNetwork(asset: string): string {
    const networks: Record<string, string> = {
      BTC: "BITCOIN",
      ETH: "ETHEREUM",
      USDT: "ERC20",
      USDC: "ERC20",
      SHIB: "ERC20",
      SOL: "SOLANA",
      BCH: "BITCOIN_CASH",
      LTC: "LITECOIN",
      DOGE: "DOGECOIN",
      RVN: "RAVENCOIN",
      POL: "POLYGON",
      ATOM: "COSMOS",
      XTZ: "TEZOS",
      AVAX: "AVALANCHE_CCHAIN",
      DOT: "POLKADOT",
    };
    return networks[asset] || asset;
  }

  async checkBalance(asset: string): Promise<number> {
    const accounts = await this.client.getAccounts();
    const list = this.normalizeAccounts(accounts);
    const acct = list.find(
      (a: any) => (a?.currency ?? a?.asset) === asset,
    );
    const value = acct?.available_balance?.value ?? acct?.balance ?? 0;
    return Number(value || 0);
  }
}
