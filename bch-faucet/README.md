<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# BCH Faucet

Community-funded Bitcoin Cash faucet: HTTP API + the static frontend recovered
from `bch-faucet-web`. Zero runtime dependencies (Node's built-in `fetch` and
`node:test` only).

## Status: REBUILD, not a restoration

This is a **reconstruction**. The original `bch-faucet` backend was a Node
service on port 3401 at `/home/livings/Projects/finance/bch-faucet`. It is not in
any of the 120 recovered repositories, and the account it ran under does not
exist on this machine. Only its *callers* survived:

| Artifact | Source | What it gave us |
|---|---|---|
| `public/index.html` | `bch-faucet-web` @ `d267514` | The exact API contract |
| `bitcoin.conf.backup` | `bch-faucet-backup` @ `beb75bd` | RPC user/port/bind, prune, walletdir |
| `faucet_watchdog.sh` | `business-health-monitor` @ `150e854` | Port 3401, health path, `.env` requirement |

Economics (house edge, min claim, sweep threshold, 30-minute cooldown) were
**inferred** from the frontend's rendering logic, not recovered from config.
They are env-tunable — see `.env.example`. Treat the defaults as a starting
point, not as the original values.

## API

Recovered from `index.html`, and enforced by `test/contract.test.js`, which
parses the real frontend and fails if the server stops satisfying it.

| Endpoint | Purpose |
|---|---|
| `GET /api/status` | `walletAddress, balance, totalClaimed, totalClaims, totalSwept, communityFund, uptime, houseEdge, minClaim, sweepThreshold` |
| `POST /api/claim` | `{address}` → `{success, amount, txid}` or a 429 with `nextClaimAt` |
| `GET /api/donate` | `{address, minimum}` |
| `GET /api/health` | `{ok, uptime, ledger}` — used by the watchdog |

Everything else is served from `public/`.

## Install

```bash
cp .env.example .env
$EDITOR .env          # set BCH_RPC_PASSWORD at minimum
node scripts/demo.mjs # verify end-to-end against a fake node, no real funds
```

Start it:

```bash
node src/server.js
# or, as a user service (no sudo needed):
mkdir -p ~/.config/systemd/user
cp deploy/bch-faucet.service deploy/bch-faucet-watchdog.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now bch-faucet.service bch-faucet-watchdog.service
```

## Money safety

This service moves real money, so the defaults are conservative:

- **It will not start without `BCH_RPC_USER` and `BCH_RPC_PASSWORD`** (exit 78).
- **It will not start if the node is unreachable** (exit 69) — better than
  serving 502s on every claim.
- **Sweeping is off unless `SWEEP_ENABLED=true`**, and that additionally
  requires a valid `SWEEP_DESTINATION`; an invalid one throws rather than
  sending. `Sweeper.sweep()` defaults to `dryRun: true`.
- Addresses are validated with a full CashAddr checksum (and legacy Base58Check),
  so a typo cannot burn a payout.
- An underfunded wallet returns 503 **before** any RPC send.
- Per-IP rate limit (60/hour default) and per-address cooldown.
- The claim journal is written `0600`.

HTTP binds to `127.0.0.1` only. Expose it through a reverse proxy; if you put
one in front, set `TRUST_PROXY=true` **only** if the proxy sets
`X-Forwarded-For`, or clients can spoof their rate-limit identity.

## Tests

```bash
npm test
```

45 tests, all passing. They cover address validation against the spec vectors
(including exhaustive single-character mutation), the ledger, every API route
and error branch, the sweeper's refusal paths, and the frontend↔API contract.

`test/fake-node.js` is an in-memory BCHN JSON-RPC server, so the suite and
`scripts/demo.mjs` exercise the real code paths with no chain and no funds.

## What is still missing

See `MISSING.md` in the parent report. In short: the BCHN node and its wallet,
the original claim ledger, and every real economic parameter.
