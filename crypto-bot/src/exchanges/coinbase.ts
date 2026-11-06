// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { CBAdvancedTradeClient } from "coinbase-api";
import { Exchange, ExchangeConfig, OrderBook, Ticker, Balance, Order, Position, NetworkInfo } from "./base.js";

export interface CoinbaseExchangeConfig {
  apiKey: string;
  apiSecret: string;
  passphrase?: string;
  baseUrl?: string;
  wsUrl?: string;
}

const STAKED_ASSET_TYPES = new Set([
  "ACCOUNT_TYPE_STAKING",
  "ACCOUNT_TYPE_STAKING_REWARD",
  "ACCOUNT_TYPE_ETH2",
  "ACCOUNT_TYPE_ETH_STAKING",
  "ACCOUNT_TYPE_SOL_STAKING",
]);

const QUOTE_PREFERENCES = ["USD", "USDC", "USDT", "BTC", "ETH", "EUR"];

export class CoinbaseExchange extends Exchange {
  private client: CBAdvancedTradeClient;
  private productCache: any[] | null = null;

  constructor(config: CoinbaseExchangeConfig) {
    super({
      apiKey: config.apiKey,
      apiSecret: config.apiSecret,
      baseUrl: config.baseUrl || "https://api.coinbase.com",
      wsUrl: config.wsUrl || "wss://ws-feed.exchange.coinbase.com",
    });
    this.client = new CBAdvancedTradeClient({
      apiKey: config.apiKey,
      apiSecret: config.apiSecret,
    });
  }

  name(): string {
    return "Coinbase";
  }

  // === Market Data ===
  async fetchTicker(symbol: string): Promise<Ticker> {
    const now = Math.floor(Date.now() / 1000);
    const [products, candles] = await Promise.all([
      this.client.getPublicProducts(),
      this.client.getPublicProductCandles({
        product_id: symbol,
        granularity: "ONE_DAY",
        start: (now - 86400).toString(),
        end: now.toString(),
      }),
    ]);

    const product = products.products.find((p: any) => p.product_id === symbol);
    const price = Number(product?.price || 0);
    const last = Number(candles.candles?.[0]?.close || price);
    const bid = last * 0.9995;
    const ask = last * 1.0005;

    return {
      symbol,
      bid,
      ask,
      last,
      volume: Number(candles.candles?.[0]?.volume || 0),
      timestamp: Date.now(),
    };
  }

  async fetchOrderBook(symbol: string, limit = 50): Promise<OrderBook> {
    const data = await this.client.getPublicProductBook({ product_id: symbol, limit });
    return {
      bids: (data.pricebook?.bids || []).map((b: any) => [Number(b.price), Number(b.size)]),
      asks: (data.pricebook?.asks || []).map((a: any) => [Number(a.price), Number(a.size)]),
    };
  }

  // === Trading ===
  async createOrder(
    symbol: string,
    side: "buy" | "sell",
    type: "limit" | "market",
    amount: number,
    price?: number,
  ): Promise<Order> {
    const orderConfig: any = {
      product_id: symbol,
      side: side.toUpperCase(),
      order_configuration: {},
    };

    if (type === "market") {
      orderConfig.order_configuration.market_market_ioc = {
        base_size: amount.toString(),
      };
    } else {
      orderConfig.order_configuration.limit_limit_gtc = {
        base_size: amount.toString(),
        limit_price: price!.toString(),
      };
    }

    const result = await this.client.submitOrder(orderConfig);
    const success = result.success_response;
    const error = result.error_response;

    return {
      id: success?.order_id || error?.error || "unknown",
      symbol,
      side,
      type,
      price: price || 0,
      amount,
      filled: 0,
      status: success?.order_id ? "open" : "canceled",
      timestamp: Date.now(),
    };
  }

  async cancelOrder(orderId: string, symbol: string): Promise<boolean> {
    await this.client.cancelOrders({ order_ids: [orderId] });
    return true;
  }

  // === Account ===
  async fetchBalance(): Promise<Balance[]> {
    const accounts = await this.client.getAccounts();
    return accounts.accounts
      .filter((a: any) => Number(a.balance?.value || 0) > 0)
      .map((a: any) => {
        const free = Number(a.available_balance?.value || 0);
        const locked = Number(a.hold?.value || 0);
        const total = Number(a.balance?.value || 0);
        const staked = Math.max(0, total - free - locked);
        return {
          asset: a.currency,
          free,
          locked,
          total,
          staked,
        };
      });
  }

  async fetchOpenOrders(symbol: string): Promise<Order[]> {
    const data = await this.client.getOrders({ product_ids: [symbol], order_status: ["OPEN"] });
    return (data.orders || []).map((o: any) => ({
      id: o.order_id,
      symbol: o.product_id,
      side: o.side?.toLowerCase(),
      type: o.order_type?.toLowerCase().includes("market") ? "market" : "limit",
      price: Number(o.limit_price || 0),
      amount: Number(o.base_size || 0),
      filled: Number(o.filled_size || 0),
      status: o.status?.toLowerCase(),
      timestamp: Date.parse(o.created_time),
    }));
  }

  async fetchPositions(symbol?: string): Promise<Position[]> {
    const data = await this.client.getAccounts();
    return data.accounts
      .filter((a: any) => Number(a.balance?.value || 0) > 0 && (!symbol || a.currency === symbol.split("-")[0]))
      .map((a: any) => ({
        symbol: symbol || `${a.currency}-USD`,
        side: "long" as const,
        size: Number(a.balance?.value || 0),
        entryPrice: 0,
        markPrice: 0,
        pnl: 0,
        pnlPercent: 0,
      }));
  }

  // === Withdrawal ===
  async withdraw(
    asset: string,
    amount: number,
    address: string,
    network?: string,
  ): Promise<string> {
    throw new Error("Withdrawal not supported via Coinbase Advanced Trade API. Use CoinbaseSink for profit sweeping.");
  }

  // === Network info ===
  async fetchNetworks(asset: string): Promise<NetworkInfo[]> {
    return [];
  }

  private getDefaultNetwork(asset: string): string {
    const networks: Record<string, string> = {
      BTC: "BITCOIN",
      ETH: "ETHEREUM",
      USDT: "ERC20",
      USDC: "ERC20",
      SOL: "SOLANA",
      BCH: "BITCOIN_CASH",
      LTC: "LITECOIN",
      DOGE: "DOGECOIN",
      RVN: "RAVENCOIN",
      AVAX: "AVALANCHE_C",
      MATIC: "POLYGON",
      DOT: "POLKADOT",
      ATOM: "COSMOS",
      LINK: "ERC20",
      UNI: "ERC20",
      SHIB: "ERC20",
      PEPE: "ERC20",
    };
    return networks[asset] || "ERC20";
  }

  // === Dynamic pair discovery ===
  private async loadProducts(): Promise<any[]> {
    if (this.productCache) return this.productCache;
    const data = await this.client.getPublicProducts();
    this.productCache = data.products || [];
    return this.productCache!;
  }

  async fetchTradablePairs(assets: string[]): Promise<string[]> {
    const products = await this.loadProducts();
    const available = new Set(
      products.map((p: any) => p.product_id as string),
    );

    const pairs: string[] = [];
    for (const base of assets) {
      for (const quote of QUOTE_PREFERENCES) {
        const pair = `${base}-${quote}`;
        if (available.has(pair)) {
          pairs.push(pair);
          break;
        }
      }
    }
    return pairs;
  }

  async getAvailableQuoteCurrencies(base: string): Promise<string[]> {
    const products = await this.loadProducts();
    const quotes: string[] = [];
    for (const p of products) {
      const [pBase, pQuote] = p.product_id.split("-");
      if (pBase === base && QUOTE_PREFERENCES.includes(pQuote)) {
        quotes.push(pQuote);
      }
    }
    return quotes.sort(
      (a, b) => QUOTE_PREFERENCES.indexOf(a) - QUOTE_PREFERENCES.indexOf(b),
    );
  }

  async getStakedAssets(): Promise<string[]> {
    const accounts = await this.client.getAccounts();
    return accounts.accounts
      .filter((a: any) => {
        const total = Number(a.balance?.value || 0);
        const free = Number(a.available_balance?.value || 0);
        return total > 0 && free === 0;
      })
      .map((a: any) => a.currency);
  }

  async getUnstakedBalances(): Promise<Balance[]> {
    const all = await this.fetchBalance();
    return all.filter((b) => b.free > 0);
  }

  async fetchTotalUsdValue(): Promise<number> {
    const balances = await this.fetchBalance();
    const products = await this.loadProducts();
    let total = 0;

    for (const b of balances) {
      if (b.asset === "USD") {
        total += b.free;
        continue;
      }
      const usdPair = products.find(
        (p: any) => p.product_id === `${b.asset}-USD`,
      );
      if (usdPair) {
        total += b.free * Number(usdPair.price || 0);
      }
    }
    return total;
  }
}
