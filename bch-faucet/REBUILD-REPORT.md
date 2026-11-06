<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# BCH Faucet — Investigation and Rebuild Report

Compiled 2026-09-26. No sudo was used; nothing was installed system-wide.

## Bottom line

The faucet's **backend never existed in any recoverable repository**. What
survived is the frontend, a node config backup, and a watchdog that referenced
the service. I rebuilt a working backend from those contracts at
`/home/livings/Projects/bch-faucet` — 45 tests passing, verified end-to-end
against a fake node.

**No BCHN node, no wallet, and no claim ledger exist on this machine, so the
faucet cannot pay out and was never able to.** No real funds moved.

## What the evidence actually shows

Searched all 120 repo clones: every `bch`/`faucet` filename and every
`sweepThreshold`/`houseEdge`/`3401`/`bch-faucet.service` string across full git
history (literal `-S` search, all branches). Only three repos are relevant:

| Repo | Commit | Contributes |
|---|---|---|
| `bch-faucet-web` | `d267514` | `index.html` — the entire API contract. Public GitHub Pages repo. |
| `bch-faucet-backup` | `beb75bd` | `bitcoin.conf.backup`. Private. |
| `business-health-monitor` | `150e854` | `faucet_watchdog.sh` — port 3401, `/api/status`, `.env` required |

`faucet-logins` is Reddit/Google signup automation, unrelated (as you noted).
`crypto-bot/src/faucets/*` is Freebitco/Cointiply browser automation — it
matched only on the word "faucet" and shares no code with this project.

### The wallet backup is empty

`bch-faucet-backup/wallet-backup/wallet.dat` is a 132-byte **Git LFS pointer**,
not a wallet. `git-lfs` is not installed and cannot be installed without sudo,
so I queried the LFS batch API directly with the `gh` token:

```json
{"error": {"code": 404, "message": "Object does not exist on the server"}}
```

**The LFS object was never uploaded, or was deleted.** The repo holds a
pointer to content that does not exist. `wallet.dat` (1.3 MB) and the 1 MB
BDB log are unrecoverable from these repos.

### Independent confirmation

`~/Projects/zen-hardening/bchn-monitor.py status` (already on this machine)
agrees without my input:

```
node installed : False        bchn.service : inactive
wallet dir     : /home/livings/.bitcoin-cash/wallets  exists: False
[CRITICAL] wallet-dir-missing — "retained and never uploaded anywhere,
            so it was on the old host only"
```

## The reconstruction

`/home/livings/Projects/bch-faucet` — Node, zero runtime dependencies.

- `src/cashaddr.js` — full CashAddr validation (polymod checksum, all three
  prefixes, P2PKH/P2SH) plus legacy Base58Check, and an encoder.
- `src/rpc.js` — BCHN JSON-RPC over basic auth, timeouts.
- `src/ledger.js` — append-only JSONL claim journal, `0600`, corrupt lines skipped.
- `src/server.js` — `/api/status`, `/api/claim`, `/api/donate`, `/api/health`,
  static frontend, per-IP rate limit, per-address cooldown.
- `src/sweeper.js` — sweep logic, **disabled by default**, dry-run by default.
- `deploy/` — systemd **user** units (no root) for the service and watchdog.
- `test/` — 45 tests including a contract test that parses the real
  `index.html` and fails if the server stops satisfying what the frontend reads.

`public/index.html` is the recovered file byte-for-byte (md5 verified
`672bdd090506a3006a9c19686c39800b`).

### Money safety

- Refuses to start without `BCH_RPC_USER`/`BCH_RPC_PASSWORD` → exit 78.
- Refuses to start if the node is unreachable → exit 69. Both verified.
- Sweeping off unless `SWEEP_ENABLED=true` **and** a valid destination; invalid
  destination throws rather than sends. `sweep()` defaults to `dryRun: true`.
- Underfunded wallet returns 503 **before** any send.
- Binds `127.0.0.1` only.

### Verification performed

- 45/45 tests pass.
- `node scripts/demo.mjs` — real server subprocess over real HTTP: status,
  donate, a successful claim (0.00095 BCH = 0.001 × 0.95), a cooldown 429, a
  bad-checksum 400, a missing-address 400, and the frontend served. One
  transaction on the fake node, exactly the claim, no sweep.
- Both systemd units pass `systemd-analyze --user verify`.
- Watchdog `--once` verified: refuses to auto-heal with no `.env`, and never
  logs the password value.
- No listener on 8332/8333; no wallet directory; no process left running.

I did not use a browser — the tool blocks loopback URLs. The contract test
covers the frontend/server agreement by parsing the actual HTML instead.

## What is missing — precise list

**Blocking a live faucet:**

1. **A BCHN node.** Not installed. Needs `pacman`/AUR → **requires sudo**.
2. **The hot wallet.** `~/.bitcoin-cash/wallets` is gone. The LFS backup is a
   dead pointer. If it held coins, they are on the old disk or another backup.
3. **The RPC password.** In the old `bitcoin.conf`, not recoverable, and the
   backup copy is `rpcpassword=<REDACTED>`. Must be set fresh in a new `.env`.
4. **The claim ledger.** `totalClaims`/`totalClaimed`/`totalSwept` start at zero.
   Prior claim history is unrecoverable.
5. **Chain state.** The node would resync from genesis (the archive records
   11.7 GB of `blocks`+`chainstate` being deleted on 2026-09-24).

**Recovered, but guessed:** every economic parameter. `houseEdge=0.05`,
`minClaim=0.001`, `sweepThreshold=0.01`, 30-min cooldown and the 5× donation
target are **inferred from how `index.html` renders them**, not read from any
config. Change them in `.env` if you remember the real values. The frontend's
own "~N min" badge is computed from `houseEdge` with hardcoded `0.05` factors,
so it is approximate regardless.

**Also absent:** the original source, its `package.json` and dependency list,
any nginx/Caddy config (the frontend's git log mentions a Caddy same-origin
proxy, but no config survives), the Coinbase sweep destination address, and
any record of the intended `SWEEP_DESTINATION`.

## Suggested next steps (each needs your decision or sudo)

1. Confirm the old wallet is backed up somewhere before touching BCH again.
2. `sudo pacman -S bitcoind` (or your AUR build), then create a fresh wallet
   and a fresh `rpcpassword`; do not try to resurrect the dead LFS object.
3. Set the real economic values in `.env`, then:
   `node scripts/demo.mjs` → `systemctl --user enable --now bch-faucet.service`.
4. Keep `SWEEP_ENABLED=false` until you have verified claims on-chain.
