// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import axios, { AxiosInstance } from "axios";
import crypto from "crypto";
import { Exchange, ExchangeConfig, OrderBook, Ticker, Balance, Order, Position, NetworkInfo } from "./base.js";

export class HimalayaExchange extends Exchange {
  private client: AxiosInstance;
  private ws: WebSocket | null = null;

  constructor(config: ExchangeConfig) {
    super(config);
    this.client = axios.create({
      baseURL: config.baseUrl,
      timeout: 15000,
      headers: { "Content-Type": "application/json" },
    });
  }

  name(): string {
    return "Himalaya";
  }

  // === Auth ===
  private signRequest(
    method: string,
    path: string,
    body: any = {},
  ): Record<string, string> {
    const timestamp = Date.now().toString();
    const data =
      method === "GET" ? timestamp : timestamp + JSON.stringify(body);
    const signature = crypto
      .createHmac("sha256", this.config.apiSecret)
      .update(data)
      .digest("hex");

    return {
      "X-API-KEY": this.config.apiKey,
      "X-TIMESTAMP": timestamp,
      "X-SIGNATURE": signature,
    };
  }

  private async request(
    method: string,
    path: string,
    data?: any,
  ): Promise<any> {
    const headers = this.signRequest(method, path, data);
    try {
      const res = await this.client.request({
        method,
        url: path,
        data: method !== "GET" ? data : undefined,
        params: method === "GET" ? data : undefined,
        headers: { ...headers },
      });
      return res.data;
    } catch (err: any) {
      throw new Error(
        `Himalaya API error [${method} ${path}]: ${err.response?.data?.message || err.message}`,
      );
    }
  }

  // === Market Data ===
  async fetchTicker(symbol: string): Promise<Ticker> {
    const data = await this.request("GET", "/api/v1/ticker", { symbol });
    return {
      symbol: data.symbol,
      bid: Number(data.bid),
      ask: Number(data.ask),
      last: Number(data.last),
      volume: Number(data.volume),
      timestamp: Date.now(),
    };
  }

  async fetchOrderBook(symbol: string, limit = 50): Promise<OrderBook> {
    const data = await this.request("GET", "/api/v1/depth", {
      symbol,
      limit,
    });
    return {
      bids: (data.bids || []).map((b: string[]) => [
        Number(b[0]),
        Number(b[1]),
      ]),
      asks: (data.asks || []).map((a: string[]) => [
        Number(a[0]),
        Number(a[1]),
      ]),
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
    const data = await this.request("POST", "/api/v1/order", {
      symbol,
      side: side.toUpperCase(),
      type: type.toUpperCase(),
      quantity: amount,
      price: price || 0,
    });
    return {
      id: data.orderId,
      symbol,
      side,
      type,
      price: price || 0,
      amount,
      filled: Number(data.filledQty || 0),
      status: data.status?.toLowerCase() as Order["status"],
      timestamp: Date.now(),
    };
  }

  async cancelOrder(orderId: string, symbol: string): Promise<boolean> {
    await this.request("DELETE", "/api/v1/order", { orderId, symbol });
    return true;
  }

  // === Account ===
  async fetchBalance(): Promise<Balance[]> {
    const data = await this.request("GET", "/api/v1/account");
    return (data.balances || []).map((b: any) => ({
      asset: b.asset,
      free: Number(b.free),
      locked: Number(b.locked),
      total: Number(b.free) + Number(b.locked),
      staked: 0,
    }));
  }

  async fetchOpenOrders(symbol: string): Promise<Order[]> {
    const data = await this.request("GET", "/api/v1/openOrders", { symbol });
    return (data.orders || []).map((o: any) => ({
      id: o.orderId,
      symbol: o.symbol,
      side: o.side?.toLowerCase(),
      type: o.type?.toLowerCase(),
      price: Number(o.price),
      amount: Number(o.quantity),
      filled: Number(o.filledQty || 0),
      status: o.status?.toLowerCase(),
      timestamp: o.time || Date.now(),
    }));
  }

  async fetchPositions(symbol?: string): Promise<Position[]> {
    const data = await this.request("GET", "/api/v1/positions", { symbol });
    return (data.positions || []).map((p: any) => ({
      symbol: p.symbol,
      side: p.side?.toLowerCase(),
      size: Number(p.size),
      entryPrice: Number(p.entryPrice),
      markPrice: Number(p.markPrice),
      pnl: Number(p.unrealizedPnl || 0),
      pnlPercent: Number(p.pnlPercent || 0),
    }));
  }

  async fetchNetworks(asset: string): Promise<NetworkInfo[]> {
    return [];
  }

  async fetchTradablePairs(assets: string[]): Promise<string[]> {
    return [];
  }

  // === Withdrawal ===
  async withdraw(
    asset: string,
    amount: number,
    address: string,
    network?: string,
  ): Promise<string> {
    const data = await this.request("POST", "/api/v1/withdraw", {
      asset,
      amount,
      address,
      network: asset === "USDT" ? "ERC20" : asset,
    });
    return data.withdrawId || data.id;
  }
}
