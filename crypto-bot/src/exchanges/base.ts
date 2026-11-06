// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
export interface OrderBook {
  bids: [number, number][];
  asks: [number, number][];
}

export interface Ticker {
  symbol: string;
  bid: number;
  ask: number;
  last: number;
  volume: number;
  timestamp: number;
}

export interface Balance {
  asset: string;
  free: number;
  locked: number;
  total: number;
  staked: number;
}

export interface NetworkInfo {
  asset: string;
  network: string;
  depositEnabled: boolean;
  withdrawalEnabled: boolean;
}

export interface Order {
  id: string;
  symbol: string;
  side: "buy" | "sell";
  type: "limit" | "market";
  price: number;
  amount: number;
  filled: number;
  status: "open" | "filled" | "canceled" | "partial";
  timestamp: number;
}

export interface Position {
  symbol: string;
  side: "long" | "short";
  size: number;
  entryPrice: number;
  markPrice: number;
  pnl: number;
  pnlPercent: number;
}

export interface ExchangeConfig {
  apiKey: string;
  apiSecret: string;
  baseUrl: string;
  wsUrl: string;
}

export abstract class Exchange {
  protected config: ExchangeConfig;

  constructor(config: ExchangeConfig) {
    this.config = config;
  }

  abstract name(): string;

  // Market data
  abstract fetchTicker(symbol: string): Promise<Ticker>;
  abstract fetchOrderBook(symbol: string, limit?: number): Promise<OrderBook>;

  // Trading
  abstract createOrder(
    symbol: string,
    side: "buy" | "sell",
    type: "limit" | "market",
    amount: number,
    price?: number,
  ): Promise<Order>;
  abstract cancelOrder(orderId: string, symbol: string): Promise<boolean>;

  // Account
  abstract fetchBalance(): Promise<Balance[]>;
  abstract fetchOpenOrders(symbol: string): Promise<Order[]>;
  abstract fetchPositions(symbol?: string): Promise<Position[]>;

  // Withdrawal
  abstract withdraw(
    asset: string,
    amount: number,
    address: string,
    network?: string,
  ): Promise<string>;

  // Network info for supported assets
  abstract fetchNetworks(asset: string): Promise<NetworkInfo[]>;

  // Discover all tradeable pairs for the given assets
  abstract fetchTradablePairs(assets: string[]): Promise<string[]>;

  async wait(ms: number): Promise<void> {
    return new Promise((r) => setTimeout(r, ms));
  }
}
