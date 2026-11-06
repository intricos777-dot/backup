<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Crypto Dashboard

A React + TypeScript dashboard for cryptocurrency monitoring, mining analytics, and trading operations.

## ✦ Purpose

This dashboard provides a unified interface for:
- **Market Overview**: Real-time crypto market data from CoinCap
- **Mining Monitor**: Track GPU/CPU mining operations (RVN, LTC, DOGE)
- **Trading Dashboard**: Order placement and position tracking
- **Burn Interface**: Proof-of-Burn mining for BURN tokens

## 🚀 Stack

- **Framework**: React 19 + Vite
- **Language**: TypeScript (strict mode)
- **Styling**: Tailwind CSS + shadcn/ui components
- **Data Fetching**: TanStack Query (React Query)
- **State**: React Hooks + Zustand (planned)

## 📦 Components

### Market Dashboard (`src/pages/Dashboard.tsx`)
- Live asset tracking with 5-minute refresh
- Portfolio overview with market cap totals
- Top gainers/losers tracking

### Mining Monitor (`src/pages/MiningMonitor.tsx`)
- Real-time hashrate monitoring
- Share acceptance tracking
- Block find notifications
- GPU/CPU miner control interface

### Trading Interface (`src/components/trading/`)
- Order placement (market/limit)
- Position management
- Balance display

### Burn Mining (`src/components/burn/`)
- BURN token mining interface
- Contract deployment helpers
- Transaction history

## 🛠️ Development

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Lint
npm run lint
```

## 🔧 Configuration

Create `.env` file based on `.env.example`:

```bash
VITE_COINCAP_API_KEY=your_api_key
VITE_SPACE_EDGE_API=http://localhost:8000
```

## ⚙️ Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_COINCAP_API_KEY` | CoinCap API key (optional, public tier works) | public |
| `VITE_SPACE_EDGE_API` | Space Edge mining analytics API | http://localhost:8000 |

## 📝 Status

**WIP - Work in Progress**

The dashboard core functionality is implemented but some modules are incomplete:
- [x] Market dashboard with CoinCap integration
- [x] Mining monitor with log parsing
- [x] Basic trading components
- [x] Burn mining interface
- [ ] Full trading functionality (order execution)
- [ ] Space Edge analytics integration
- [ ] Production deployment scripts

## 🔒 Security & Monitoring

This project handles cryptocurrency operations. Security monitoring required:

**System-level monitoring** (auditd):
- Key files monitored: `passwd`, `shadow`, `sudoers`, `.gnupg`
- Crypto directories: `src/lib/`, `src/components/burn/`, wallet paths
- Script: `/home/livings/bin/attack-monitor.py`
- Documentation: `~/.hermes/skills/devops/auditd-security-monitoring/`

**Application-level security**:
- Never commit private keys or wallet credentials
- Use environment variables for sensitive data
- Enable 2FA on all exchange/wallet accounts

## 📄 Licensing

See `LICENSE` and `CREDITS.md` for licensing information.