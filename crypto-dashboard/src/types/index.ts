// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
export interface BotStatus {
  status: string;
  exchange: string;
  balances: Balance[];
  coinbaseConfigured: boolean;
  timestamp: string;
}

export interface Balance {
  asset: string;
  free: number;
  locked: number;
  total: number;
  usdValue?: number;
}

export interface Position {
  symbol: string;
  side: 'long' | 'short';
  amount: number;
  entryPrice: number;
  markPrice: number;
  pnl: number;
  pnlPercent: number;
  leverage?: number;
}

export interface Ticker {
  symbol: string;
  bid: number;
  ask: number;
  last: number;
  volume: number;
  timestamp: number;
  change24h?: number;
  changePercent24h?: number;
}

export interface Order {
  id: string;
  symbol: string;
  side: 'buy' | 'sell';
  type: 'market' | 'limit';
  amount: number;
  price?: number;
  status: 'open' | 'closed' | 'cancelled' | 'pending';
  timestamp: number;
  filled?: number;
  remaining?: number;
}

export interface TradeRequest {
  symbol: string;
  side: 'buy' | 'sell';
  type?: 'market' | 'limit';
  amount: number;
  price?: number;
}

export interface SweepRequest {
  asset?: string;
}

export interface SweepResponse {
  swept: boolean;
  reason?: string;
  txid?: string;
  amount?: number;
  error?: string;
}

export interface ConfigResponse {
  bot: {
    exchange: string;
    tradingPairs: string[];
    gridLevels: number;
    gridSpreadPct: number;
    maxPositionSizeUsdt: number;
    minProfitThresholdUsdt: number;
    profitAsset: string;
    tradeIntervalMinutes: number;
  };
  himalaya: {
    baseUrl: string;
    hasKeys: boolean;
  };
  coinbase: {
    hasKeys: boolean;
  };
}

export interface Skill {
  name: string;
  exists: boolean;
  description?: string;
  createdAt?: string;
}

export interface SkillCreateRequest {
  name: string;
  description?: string;
  content: string;
  source?: string;
}

export interface AgentMessage {
  role: string;
  content: string;
  source: string;
  timestamp: string;
}

export interface WebSocketMessage {
  type: 'ticker' | 'error' | 'subscribed';
  symbol?: string;
  bid?: number;
  ask?: number;
  last?: number;
  volume?: number;
  message?: string;
}

export interface BURNTokenInfo {
  name: string;
  ticker: string;
  category: string;
  network: string;
  mintRate: number;
  targetPrice: number;
  standard: string;
  supply: string;
  contractAddress?: string;
}

export interface BurnMintRequest {
  amountBCH: number;
  privateKey: string;
  burnCategory: string;
  contractAddress: string;
  network: string;
}

export interface BurnMintResponse {
  success: boolean;
  txid?: string;
  minted?: string;
  error?: string;
  explorerUrl?: string;
}

export interface User {
  id: string;
  email: string;
  name?: string;
  plan: 'free' | 'pro' | 'enterprise';
  apiKeys?: {
    himalaya?: boolean;
    coinbase?: boolean;
    bch?: boolean;
  };
}

export interface BillingPlan {
  id: string;
  name: string;
  price: number;
  interval: 'month' | 'year';
  features: string[];
  stripePriceId?: string;
}

export interface ApiError {
  message: string;
  code?: string;
  status?: number;
}