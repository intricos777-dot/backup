// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import express from 'express';
import { createServer } from 'http';
import { WebSocketServer, WebSocket } from 'ws';
import { v4 as uuid } from 'uuid';
import { randomBytes } from 'crypto';
import { config } from 'dotenv';
import { appendFileSync, existsSync, mkdirSync } from 'fs';
import { join } from 'path';

config();

import type {
  Order, Trade, Balance, Ticker, OrderBook, Position, SymbolInfo,
  Side, OrderStatus, OrderType,
} from './types.js';

const PORT = Number(process.env.PORT || 3050);
const LOG_DIR = process.env.LOG_DIR || './data';

const SYMBOLS: SymbolInfo[] = [
  { symbol: 'BTC-USDT', baseAsset: 'BTC', quoteAsset: 'USDT', pricePrecision: 2, quantityPrecision: 6, minQty: 0.0001, maxQty: 100, minNotional: 10, tickSize: 0.01, stepSize: 0.000001 },
  { symbol: 'ETH-USDT', baseAsset: 'ETH', quoteAsset: 'USDT', pricePrecision: 2, quantityPrecision: 5, minQty: 0.001, maxQty: 1000, minNotional: 10, tickSize: 0.01, stepSize: 0.00001 },
  { symbol: 'SOL-USDT', baseAsset: 'SOL', quoteAsset: 'USDT', pricePrecision: 2, quantityPrecision: 2, minQty: 0.01, maxQty: 10000, minNotional: 10, tickSize: 0.01, stepSize: 0.01 },
  { symbol: 'RVN-USDT', baseAsset: 'RVN', quoteAsset: 'USDT', pricePrecision: 4, quantityPrecision: 0, minQty: 1, maxQty: 1000000, minNotional: 5, tickSize: 0.0001, stepSize: 1 },
  { symbol: 'LTC-USDT', baseAsset: 'LTC', quoteAsset: 'USDT', pricePrecision: 2, quantityPrecision: 4, minQty: 0.001, maxQty: 5000, minNotional: 10, tickSize: 0.01, stepSize: 0.0001 },
];

const app = express();
app.use(express.json());

const server = createServer(app);
const wss = new WebSocketServer({ server, path: '/ws' });

let orders: Order[] = [];
let trades: Trade[] = [];
let balances: Balance[] = [
  { asset: 'BTC', free: 0.5, locked: 0 },
  { asset: 'ETH', free: 5, locked: 0 },
  { asset: 'SOL', free: 50, locked: 0 },
  { asset: 'RVN', free: 10000, locked: 0 },
  { asset: 'LTC', free: 20, locked: 0 },
  { asset: 'USDT', free: 50000, locked: 0 },
];

const currentPrices: Record<string, number> = {
  'BTC-USDT': 68500,
  'ETH-USDT': 3450,
  'SOL-USDT': 145,
  'RVN-USDT': 0.018,
  'LTC-USDT': 85,
};

function ensureDir(dir: string) {
  if (!existsSync(dir)) mkdirSync(dir, { recursive: true });
}

function log(type: string, data: unknown) {
  ensureDir(LOG_DIR);
  const entry = JSON.stringify({ type, data, timestamp: new Date().toISOString() }) + '\n';
  appendFileSync(join(LOG_DIR, 'exchange.log'), entry);
}

function getWsClients(): WebSocket[] {
  const clients: WebSocket[] = [];
  wss.clients.forEach((c) => { if (c.readyState === WebSocket.OPEN) clients.push(c); });
  return clients;
}

function broadcast(channel: string, data: unknown) {
  const msg = JSON.stringify({ channel, ...data as object });
  getWsClients().forEach((c) => c.send(msg));
}

function generateTicker(symbol: string): Ticker {
  const base = currentPrices[symbol] || 100;
  const spread = base * 0.001;
  return {
    symbol,
    bid: base - spread,
    ask: base + spread,
    last: base,
    volume: Math.random() * 1000 + 100,
    timestamp: Date.now(),
  };
}

function generateOrderBook(symbol: string, levels = 10): OrderBook {
  const base = currentPrices[symbol] || 100;
  const bids: [number, number][] = [];
  const asks: [number, number][] = [];
  for (let i = 0; i < levels; i++) {
    const bidPrice = base * (1 - (i + 1) * 0.001);
    const askPrice = base * (1 + (i + 1) * 0.001);
    bids.push([Number(bidPrice.toFixed(2)), Math.random() * 10 + 0.1]);
    asks.push([Number(askPrice.toFixed(2)), Math.random() * 10 + 0.1]);
  }
  return { symbol, bids, asks, timestamp: Date.now() };
}

function getBalance(asset: string): Balance {
  return balances.find((b) => b.asset === asset) || { asset, free: 0, locked: 0 };
}

function updateBalance(asset: string, freeDelta: number, lockedDelta = 0) {
  const b = getBalance(asset);
  b.free = Math.max(0, b.free + freeDelta);
  b.locked = Math.max(0, b.locked + lockedDelta);
}

function matchOrder(order: Order): Order {
  if (order.status !== 'NEW') return order;

  const ticker = generateTicker(order.symbol);
  const matchPrice = order.type === 'MARKET' ? ticker.last : order.price;
  let fillQty = order.type === 'MARKET' ? order.quantity : Math.min(order.quantity, Math.random() * order.quantity);

  const side = order.side;
  const baseAsset = order.symbol.split('-')[0];
  const quoteAsset = order.symbol.split('-')[1];
  const fillCost = fillQty * matchPrice;

  if (side === 'BUY') {
    const quote = getBalance(quoteAsset);
    const maxBuy = (quote.free + quote.locked) / matchPrice;
    fillQty = Math.min(fillQty, maxBuy);
    updateBalance(quoteAsset, -fillCost, 0);
    updateBalance(baseAsset, fillQty, 0);
  } else {
    const base = getBalance(baseAsset);
    fillQty = Math.min(fillQty, base.free + base.locked);
    updateBalance(baseAsset, -fillQty, 0);
    updateBalance(quoteAsset, fillCost, 0);
  }

  const trade: Trade = {
    id: uuid(),
    orderId: order.id,
    symbol: order.symbol,
    side,
    price: matchPrice,
    quantity: fillQty,
    timestamp: Date.now(),
    isBuyerMaker: side === 'SELL',
  };
  trades.push(trade);
  log('TRADE', trade);
  broadcast('trade', trade);

  const filled = fillQty >= order.quantity;
  order.status = filled ? 'FILLED' : 'PARTIALLY_FILLED';
  order.filledQty = fillQty;
  order.updatedAt = Date.now();

  broadcast('order', order);
  return order;
}

// ── REST Endpoints ──────────────────────────────────────────────

app.get('/api/v1/ping', (_req, res) => res.json({ pong: true, timestamp: Date.now() }));

app.get('/api/v1/exchange-info', (_req, res) => res.json({ symbols: SYMBOLS }));

app.get('/api/v1/ticker/24hr', (_req, res) => {
  const tickers = SYMBOLS.map((s) => {
    const t = generateTicker(s.symbol);
    return { ...t, change24h: (Math.random() - 0.5) * 5, high24h: t.last * 1.05, low24h: t.last * 0.95, changePercent24h: (Math.random() - 0.5) * 10 };
  });
  res.json(tickers);
});

app.get('/api/v1/ticker/price', (_req, res) => {
  res.json(SYMBOLS.map((s) => ({ symbol: s.symbol, price: currentPrices[s.symbol] })));
});

app.get('/api/v1/ticker/bookTicker', (_req, res) => {
  res.json(SYMBOLS.map((s) => generateTicker(s.symbol)));
});

app.get('/api/v1/depth', (req, res) => {
  const symbol = (req.query.symbol as string) || 'BTC-USDT';
  const limit = Number(req.query.limit) || 10;
  res.json(generateOrderBook(symbol, Math.min(limit, 100)));
});

app.get('/api/v1/account', (_req, res) => {
  res.json({
    balances: balances.map((b) => ({ asset: b.asset, free: String(b.free), locked: String(b.locked) })),
    canTrade: true,
    accountType: 'SPOT',
  });
});

app.post('/api/v1/order', (req, res) => {
  const { symbol, side, type, quantity, price, timeInForce } = req.body;
  if (!symbol || !side || !type || !quantity) {
    res.status(400).json({ error: 'Missing required fields: symbol, side, type, quantity' });
    return;
  }

  const symbolInfo = SYMBOLS.find((s) => s.symbol === symbol);
  if (!symbolInfo) { res.status(400).json({ error: `Unknown symbol: ${symbol}` }); return; }

  if (quantity < symbolInfo.minQty || quantity > symbolInfo.maxQty) {
    res.status(400).json({ error: `Quantity must be between ${symbolInfo.minQty} and ${symbolInfo.maxQty}` });
    return;
  }

  const order: Order = {
    id: uuid(),
    clientOrderId: req.body.clientOrderId || uuid(),
    symbol,
    side: side.toUpperCase() as Side,
    type: type.toUpperCase() as OrderType,
    timeInForce: (timeInForce || 'GTC').toUpperCase() as Order['timeInForce'],
    price: price || 0,
    quantity,
    filledQty: 0,
    status: 'NEW',
    createdAt: Date.now(),
    updatedAt: Date.now(),
  };

  const baseAsset = symbol.split('-')[0];
  const quoteAsset = symbol.split('-')[1];
  const quote = getBalance(quoteAsset);
  const base = getBalance(baseAsset);

  if (side.toUpperCase() === 'BUY') {
    const cost = type.toUpperCase() === 'MARKET' ? quantity * (generateTicker(symbol).last || price || 0) : quantity * price;
    if (quote.free < cost) {
      res.status(400).json({ error: `Insufficient ${quoteAsset}: have ${quote.free}, need ${cost}` });
      return;
    }
    updateBalance(quoteAsset, 0, cost);
  } else {
    if (base.free < quantity) {
      res.status(400).json({ error: `Insufficient ${baseAsset}: have ${base.free}, need ${quantity}` });
      return;
    }
    updateBalance(baseAsset, 0, quantity);
  }

  orders.push(order);
  log('ORDER_CREATED', order);
  broadcast('order', order);

  if (type.toUpperCase() === 'MARKET') {
    matchOrder(order);
  }

  res.json(order);
});

app.delete('/api/v1/order/:id', (req, res) => {
  const order = orders.find((o) => o.id === req.params.id);
  if (!order) { res.status(404).json({ error: 'Order not found' }); return; }

  if (order.status === 'FILLED' || order.status === 'CANCELED') {
    res.status(400).json({ error: `Order already ${order.status}` });
    return;
  }

  const unfilled = order.quantity - order.filledQty;
  if (unfilled > 0) {
    const baseAsset = order.symbol.split('-')[0];
    const quoteAsset = order.symbol.split('-')[1];
    if (order.side === 'BUY') {
      const cost = unfilled * order.price;
      updateBalance(quoteAsset, cost, -cost);
    } else {
      updateBalance(baseAsset, unfilled, -unfilled);
    }
  }

  order.status = 'CANCELED';
  order.updatedAt = Date.now();
  log('ORDER_CANCELED', order);
  broadcast('order', order);

  res.json(order);
});

app.get('/api/v1/order/:id', (req, res) => {
  const order = orders.find((o) => o.id === req.params.id);
  if (!order) { res.status(404).json({ error: 'Order not found' }); return; }
  res.json(order);
});

app.get('/api/v1/orders', (req, res) => {
  const symbol = req.query.symbol as string;
  const status = req.query.status as string;
  let filtered = orders;
  if (symbol) filtered = filtered.filter((o) => o.symbol === symbol);
  if (status) filtered = filtered.filter((o) => o.status === status);
  res.json(filtered.slice(-100));
});

app.get('/api/v1/trades', (req, res) => {
  const symbol = req.query.symbol as string;
  const filtered = symbol ? trades.filter((t) => t.symbol === symbol) : trades;
  res.json(filtered.slice(-200));
});

app.get('/api/v1/balances', (_req, res) => res.json(balances));

// ── WebSocket ───────────────────────────────────────────────────

wss.on('connection', (ws) => {
  ws.send(JSON.stringify({ channel: 'welcome', message: 'Connected to Himalaya Exchange' }));

  ws.on('message', (data) => {
    try {
      const msg = JSON.parse(data.toString());
      if (msg.type === 'subscribe' && msg.symbols) {
        ws.send(JSON.stringify({ channel: 'subscribed', symbols: msg.symbols }));
      }
    } catch { }
  });
});

// ── Market Simulator ────────────────────────────────────────────

function simulateMarket() {
  for (const symbol of Object.keys(currentPrices)) {
    const change = (Math.random() - 0.5) * currentPrices[symbol] * 0.002;
    currentPrices[symbol] = Math.max(currentPrices[symbol] * 0.9, currentPrices[symbol] + change);
    const ticker = generateTicker(symbol);
    broadcast('ticker', ticker);
  }
}

setInterval(simulateMarket, 3000);

// Unfilled market orders get matched after a delay
setInterval(() => {
  for (const order of orders) {
    if (order.status === 'NEW' || order.status === 'PARTIALLY_FILLED') {
      matchOrder(order);
    }
  }
}, 5000);

// ── Start ───────────────────────────────────────────────────────

server.listen(PORT, '127.0.0.1', () => {
  console.log(`Himalaya Exchange API running on http://localhost:${PORT}`);
  console.log(`WebSocket: ws://localhost:${PORT}/ws`);
  console.log(`Trading pairs: ${SYMBOLS.map((s) => s.symbol).join(', ')}`);
  console.log('No KYC, no rate limits, no restrictions — fully unlocked.');
});

export { app, server };
