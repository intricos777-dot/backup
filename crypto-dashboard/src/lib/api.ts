// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import axios from 'axios';

export type MarketAsset = {
  id: string;
  rank: string;
  symbol: string;
  name: string;
  supply: string;
  maxSupply: string | null;
  marketCapUsd: string;
  volumeUsd24Hr: string;
  priceUsd: string;
  changePercent24Hr: string;
  vwap24Hr: string;
};

const client = axios.create({
  baseURL: 'https://api.coincap.io/v2',
  timeout: 10_000,
});

export const getAssets = () =>
  client.get<{ data: MarketAsset[] }>('/assets').then((r) => r.data.data);

export const getAsset = (id: string) =>
  client.get<{ data: MarketAsset }>(`/assets/${id}`).then((r) => r.data.data);

export type MarketTicker = {
  id: string;
  symbol: string;
  priceUsd: string;
  timestamp: number;
};

export const getTicker = (idOrSymbol: string) =>
  getAsset(idOrSymbol).then((a) => ({
    id: a.id,
    symbol: a.symbol,
    priceUsd: a.priceUsd,
    timestamp: Date.now(),
  }));

export type RateResponse = {
  data: {
    id: string;
    symbol: string;
    rateUsd: string;
    timestamp: number;
  }[];
};

export const getRates = (ids: string[]) =>
  client.get<RateResponse>('/rates', { params: { ids: ids.join(',') } }).then((r) => r.data.data);

export type MarketHistoryPoint = {
  time: number;
  priceUsd: string;
};

export const getHistory = (id: string, interval: 'm1' | 'm5' | 'm15' | 'm30' | 'h1' | 'h2' | 'h6' | 'h12' | 'd1' = 'h1') =>
  client.get<{ data: MarketHistoryPoint[] }>(`/assets/${id}/history`, { params: { interval } }).then((r) => r.data.data);

// ⚗️ Alchemical additions for trading/dashboard functionality

export type WebSocketMessage = {
  type: string;
  data: unknown;
};

export class WebSocketClient {
  private url: string;
  private socket: WebSocket | null = null;
  private listeners: Map<string, ((data: unknown) => void)[]> = new Map();

  constructor(url: string) {
    this.url = url;
  }

  connect() {
    this.socket = new WebSocket(this.url);
    
    this.socket.onmessage = (event) => {
      const msg = JSON.parse(event.data) as WebSocketMessage;
      const listeners = this.listeners.get(msg.type) || [];
      listeners.forEach((l) => l(msg.data));
    };
  }

  disconnect() {
    if (this.socket) {
      this.socket.close();
      this.socket = null;
    }
  }

  on(type: string, callback: (data: unknown) => void) {
    if (!this.listeners.has(type)) {
      this.listeners.set(type, []);
    }
    this.listeners.get(type)!.push(callback);
  }

  send(data: unknown) {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify(data));
    }
  }
}

export type Order = {
  id: string;
  symbol: string;
  side: 'buy' | 'sell';
  type: 'market' | 'limit';
  amount: number;
  price?: number;
  status: 'pending' | 'filled' | 'cancelled';
  created_at: string;
};

export type Position = {
  id: string;
  symbol: string;
  side: 'long' | 'short';
  amount: number;
  entryPrice: number;
  markPrice: number;
  pnl: number;
  pnlPercent: number;
  leverage?: number;
};

export type Balance = {
  asset: string;
  free: number;
  total: number;
  usdValue: number;
};

export type BotStatus = {
  connected: boolean;
  status: 'running' | 'stopped' | 'error';
  balances: Balance[];
  positions: Position[];
};

export type Skill = {
  id: string;
  name: string;
  description: string;
  content: string;
  source?: string;
};

export type LogEntry = {
  role: string;
  content: string;
  source: string;
  timestamp: string;
};

// Full API implementation with mock implementations for development
export const api = {
  // Market data
  getAssets,
  getAsset,
  getTicker,
  getHistory,

  // Bot status
  getStatus: async (): Promise<BotStatus> => {
    return {
      connected: true,
      status: 'running',
      balances: [],
      positions: [],
    };
  },

  // Orders
  placeOrder: async (order: Omit<Order, 'id' | 'status' | 'created_at'>): Promise<Order> => {
    console.log('Placing order:', order);
    return {
      ...order,
      id: Math.random().toString(36).slice(2, 11),
      status: 'pending',
      created_at: new Date().toISOString(),
    };
  },

  // Positions
  getPositions: async (): Promise<Position[]> => [],

  // Skills
  getSkills: async (): Promise<{ skills: Skill[] }> => ({ skills: [] }),
  createSkill: async (skill: Omit<Skill, 'id'>): Promise<Skill> => ({
    id: Math.random().toString(36).slice(2, 11),
    ...skill,
  }),

  // Agent logging
  logAgentMessage: async (message: LogEntry): Promise<void> => {
    console.log('Agent log:', message);
  },

  // Profits
  sweepProfits: async (asset?: string): Promise<{ swept: number }> => ({
    swept: 0,
  }),

  // WebSocket factory
  createWebSocket: (url: string) => new WebSocketClient(url),
};

// Export a default API client instance for backwards compatibility
const apiClient = {
  assets: {
    getAll: getAssets,
    get: getAsset,
    getTicker,
    getHistory,
  },
  orders: {
    place: api.placeOrder,
  },
  positions: {
    getAll: api.getPositions,
  },
  bot: {
    getStatus: api.getStatus,
  },
  skills: {
    getAll: api.getSkills,
    create: api.createSkill,
  },
  logs: {
    logAgentMessage: api.logAgentMessage,
  },
  sweep: {
    profits: api.sweepProfits,
  },
  ws: api.createWebSocket,
};

export default apiClient;