<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Crypto Bot — Himalaya Exchange → Coinbase

Autonomous trading bot that trades on Himalaya Exchange and routes profits to Coinbase. Includes a local HTTP API that agents (Lia, etc.) can call.

## System Overview

```
Crypto Bot (your system)
├── Exchange Connector  ← Himalaya Exchange API
├── Grid Strategy       ← automated trading logic
├── Profit Sink         ← sends profits to Coinbase
├── Opensea Exchange    ← NFT marketplace integration
├── HTTP API :4123      ← Lia / agents interface
└── BURN Token         ← optional BCH miner
```

## Setup

```bash
cp .env.example .env
# Edit .env with your API keys
npm install
```

### .env Configuration

| Variable | Description |
|---|---|
| `HIMALAYA_API_KEY` | Your Himalaya Exchange API key |
| `HIMALAYA_API_SECRET` | Your Himalaya Exchange API secret |
| `HIMALAYA_BASE_URL` | API endpoint (default: `https://api.himalaya.exchange`) |
| `COINBASE_API_KEY` | Coinbase Advanced Trade API key |
| `COINBASE_API_SECRET` | Coinbase Advanced Trade API secret |
| `PROFIT_DESTINATION_EMAIL` | Your Coinbase email (intricos73@gmail.com) |
| `OPENSEA_API_KEY` | Opensea API key (optional) |
| `OPENSEA_NETWORK` | Opensea network (mainnet, rinkeby, goerli, polygon, arbitrum) |
| `OPENSEA_TRANSFER_PROXY` | Opensea transfer proxy address (optional) |
| `TRADING_PAIR` | e.g. `BTC-USDT` |
| `GRID_LEVELS` | Number of grid buy/sell levels |
| `MAX_POSITION_SIZE_USDT` | Capital per position |

## Running

```bash
# Full bot (trading + API server)
npm start

# API server only (for agent integration)
npm run server
```

## HTTP API (for Lia / agents)

| Method | Path | Description |
|---|---|---|
| `GET` | `/status` | Bot health + balances |
| `GET` | `/positions` | Open positions |
| `GET` | `/ticker/BTC-USDT` | Current market price |
| `POST` | `/trade` | Execute a trade |
| `POST` | `/sweep` | Send all profits to Coinbase |
| `GET` | `/config` | Current config (keys masked) |

Example agent call:
```bash
curl http://localhost:4123/status
curl -X POST http://localhost:4123/sweep -H 'Content-Type: application/json' -d '{"asset":"USDT"}'
```

## BURN Token (BCH)

See `../bch-burn-token/` for the BURN token mining project.

## Architecture

```
src/
├── config/default.ts     # Config + logger
├── exchanges/
│   ├── base.ts           # Exchange interface
│   ├── himalaya.ts       # Himalaya Exchange connector
│   └── index.ts
├── strategies/
│   ├── base.ts           # Strategy interface
│   ├── grid.ts           # Grid trading strategy
│   └── index.ts
├── sinks/
│   ├── coinbase.ts       # Coinbase profit router
│   └── index.ts
├── server/
│   └── api.ts            # Local HTTP API
└── index.ts              # Orchestrator
```
