// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import axios, { AxiosInstance } from "axios";
import crypto from "crypto";
import { Exchange, ExchangeConfig, OrderBook, Ticker, Balance, Order, Position, NetworkInfo } from "./base.js";

export class KrakenExchange extends Exchange {
  private client: AxiosInstance;
  private ws: WebSocket | null = null;

  constructor(config: ExchangeConfig) {
    super(config);
    this.client = axios.create({
      baseURL: config.baseUrl || "https://api.kraken.com",
      timeout: 15000,
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
  }

  name(): string {
    return "Kraken";
  }

  private krakenSymbol(symbol: string): string {
    const map: Record<string, string> = {
      "BTC-USDT": "XBTUSDT",
      "ETH-USDT": "ETHUSDT",
      "SOL-USDT": "SOLUSDT",
      "AVAX-USDT": "AVAXUSDT",
      "DOGE-USDT": "DOGEUSDT",
      "LTC-USDT": "LTCUSDT",
      "RVN-USDT": "RVNUSDT",
    };
    return map[symbol] || symbol.replace("-", "");
  }

  private standardSymbol(krakenSym: string): string {
    const map: Record<string, string> = {
      "XBTUSDT": "BTC-USDT",
      "ETHUSDT": "ETH-USDT",
      "SOLUSDT": "SOL-USDT",
      "AVAXUSDT": "AVAX-USDT",
      "DOGEUSDT": "DOGE-USDT",
      "LTCUSDT": "LTC-USDT",
      "RVNUSDT": "RVN-USDT",
    };
    return map[krakenSym] || krakenSym;
  }

  private signRequest(path: string, nonce: string, body: string): string {
    const message = nonce + body;
    const secret = Buffer.from(this.config.apiSecret, "base64");
    const hash = crypto.createHash("sha256").update(message).digest();
    const hmac = crypto.createHmac("sha512", secret).update(Buffer.concat([Buffer.from(path), hash])).digest("base64");
    return hmac;
  }

  private async request(method: string, path: string, data?: Record<string, string>): Promise<any> {
    const nonce = Date.now().toString();
    const body = data ? new URLSearchParams(data).toString() : "";
    const headers = {
      "API-Key": this.config.apiKey,
      "API-Sign": this.signRequest(path, nonce, body),
    };

    try {
      const res = await this.client.request({
        method: method === "GET" ? "POST" : method,
        url: path,
        data: body,
        headers,
      });
      if (res.data.error?.length) {
        throw new Error(`Kraken API error: ${res.data.error.join(", ")}`);
      }
      return res.data.result;
    } catch (err: any) {
      throw new Error(`Kraken API error [${method} ${path}]: ${err.response?.data?.error?.join(", ") || err.message}`);
    }
  }

  async fetchTicker(symbol: string): Promise<Ticker> {
    const pair = this.krakenSymbol(symbol);
    const data = await this.request("POST", "/0/public/Ticker", { pair });
    const ticker = data[pair];
    return {
      symbol,
      bid: Number(ticker.b[0]),
      ask: Number(ticker.a[0]),
      last: Number(ticker.c[0]),
      volume: Number(ticker.v[1]),
      timestamp: Date.now(),
    };
  }

  async fetchOrderBook(symbol: string, limit = 50): Promise<OrderBook> {
    const pair = this.krakenSymbol(symbol);
    const data = await this.request("POST", "/0/public/Depth", { pair, count: limit.toString() });
    const book = data[pair];
    return {
      bids: (book.bids || []).map((b: string[]) => [Number(b[0]), Number(b[1])]),
      asks: (book.asks || []).map((a: string[]) => [Number(a[0]), Number(a[1])]),
    };
  }

  async createOrder(
    symbol: string,
    side: "buy" | "sell",
    type: "limit" | "market",
    amount: number,
    price?: number,
  ): Promise<Order> {
    const pair = this.krakenSymbol(symbol);
    const orderType = type === "market" ? "market" : "limit";
    const data = await this.request("POST", "/0/private/AddOrder", {
      pair,
      type: side,
      ordertype: orderType,
      volume: amount.toString(),
      price: price?.toString() || "",
    });

    const txid = data.txid?.[0];
    return {
      id: txid,
      symbol,
      side,
      type,
      price: price || 0,
      amount,
      filled: 0,
      status: "open",
      timestamp: Date.now(),
    };
  }

  async cancelOrder(orderId: string, symbol: string): Promise<boolean> {
    await this.request("POST", "/0/private/CancelOrder", { txid: orderId });
    return true;
  }

  async fetchBalance(): Promise<Balance[]> {
    const data = await this.request("POST", "/0/private/Balance", {});
    return Object.entries(data).map(([asset, amount]) => ({
      asset: asset.replace("X", "").replace("Z", ""),
      free: Number(amount),
      locked: 0,
      total: Number(amount),
      staked: 0,
    }));
  }

  async fetchOpenOrders(symbol: string): Promise<Order[]> {
    const data = await this.request("POST", "/0/private/OpenOrders", {});
    return Object.entries(data.open || {}).map(([id, o]: [string, any]) => ({
      id,
      symbol: this.standardSymbol(o.descr.pair),
      side: o.descr.type,
      type: o.descr.ordertype,
      price: Number(o.descr.price),
      amount: Number(o.vol),
      filled: Number(o.vol_exec),
      status: o.status,
      timestamp: o.opentm * 1000,
    }));
  }

  async fetchPositions(symbol?: string): Promise<Position[]> {
    return [];
  }

  async withdraw(asset: string, amount: number, address: string, network?: string): Promise<string> {
    const assetMap: Record<string, string> = {
      USDT: "USDT.ERC20",
      BTC: "XBT",
      ETH: "ETH",
      LTC: "LTC",
      DOGE: "DOGE",
      RVN: "RVN",
    };
    const data = await this.request("POST", "/0/private/Withdraw", {
      asset: assetMap[asset] || asset,
      amount: amount.toString(),
      key: address,
    });
    return String(data.refid);
  }

  async fetchNetworks(asset: string): Promise<NetworkInfo[]> {
    return [];
  }

  async fetchTradablePairs(assets: string[]): Promise<string[]> {
    const known: Record<string, string> = {
      BTC: "BTC-USDT",
      ETH: "ETH-USDT",
      SOL: "SOL-USDT",
      AVAX: "AVAX-USDT",
      DOGE: "DOGE-USDT",
      LTC: "LTC-USDT",
      RVN: "RVN-USDT",
    };
    return assets.filter((a) => known[a]).map((a) => known[a]);
  }
}