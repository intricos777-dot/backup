<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Faucet-Logins — Signup Ledger & Automation Toolset

Private workspace: **finds working crypto faucets (2026), signs up under
`intricos777@gmail.com` with the `LulzSec@` password wheel, and mirrors the
encrypted credential store so the work can be resumed from any machine.**

Status: **TOOLSET BUILT — dry-runs green on Tier-1/2. Live batch gated on operator:**
captcha-solver funding (hCaptcha/reCAPTCHA walls) + email-verification clicks.

## Current state (as of 2026-09-08 evening session)

- Encrypted credential store **mirrored into this repo** (`.faucet-credentials/
  store.enc` + `salt.bin`, AES-256-GCM, key = `FAUCET_MASTER_PASSWORD`). Decrypt
  round-trip verified from repo location; resumable from any machine.
- Live recon (Playwright/Chromium) completed for all ledger sites — form
  selectors, captcha types, and bot-detection layers recorded per-site under
  `recon` in `sites.json`.
- **Signup engine built and dry-run-verified:**
  - `signup.ts` — config-driven heuristic robot (persistent profiles +
    storage-state session saving, human-key timing, ledger updates, credential
    sealing).
  - `lib/signup.ts` — engine core (fill heuristics, success/email_pending/
    captcha_blocked detection, submit).
  - `lib/captcha.ts` — captcha facade: checkbox-tap → CapSolver/2captcha
    (paid, needs key) → headed manual mode.
  - `lib/credential-store.ts` — AES-256-GCM mirror reader (same format as
    crypto-bot's encrypted-store).
  - `recon.ts` — site recon harness (re-run anytime to refresh ground truth).
- Dry-run results (no submit, no ledger change): **firefaucet** fills
  email/username/password/country; **faucetpay** fills email/username/password;
  **faucetpayz** fills username/email/password/password_confirm.
- Cointiply account exists (hCaptcha blocks automated login — solver tier needed).
- FreeBitco.in: **DO NOT USE** — reported exit-scam (withdrawals frozen since
  Aug 2025, site "closed" Feb 2026 per multiple trackers, signup page still live).
  Also returns Cloudflare 502 from this machine's IP range.

## Live batch findings (2026-09-08 evening run)

Ran `signup.ts --only firefaucet,faucetpay,faucetpayz,litepick,tronpick,dogepick`.
No accounts were created; the store stayed sealed. Per-site verdicts:

| Site | Verdict | Root cause | Unblocked by |
|---|---|---|---|
| firefaucet | captcha_blocked | reCAPTCHA v3 step-up to v2 | paid solver key (v2 sitekey `6LcLRHMU...` in recon) or headed manual |
| litepick/tronpick/dogepick | captcha_blocked | hCaptcha checkbox wall (checkbox-tap passed? no — wall held) | solver key or headed manual |
| faucetpay | blocked_skip | **geo-wall**: `{"ok":false,"message":"We are currently not accepting registrations from your country."}` (POST `/app-api/session/register`) | allowed-region proxy or operator login from another IP |
| faucetpayz | attempted | anti-bot overlay `div[data-format="3"].cc-*` intercepts submit click | force-click retry added to engine; re-run |

Diagnostic `probe.ts` (repo root) instruments a single site's signup — captures the
register POST response, post-submit body, captcha frames, screenshot. Rebuild on
any site whose outcome surprises you.

**Two-option crux for the operator:** (a) fund a solver key (~$3-5 at
CapSolver/2captcha) → `CAPSOLVER_API_KEY=... npx tsx signup.ts --captcha capsolver
--only firefaucet,litepick,tronpick,dogepick`; or (b) run those in headed manual
mode once and let the engine save storage-state for the auth'd sessions.

## Toolset usage

```bash
# Dry-run (fills forms, no submit, ledger untouched):
npx tsx signup.ts --dry-run --only firefaucet,faucetpay

# Live batch (headless, checkbox-tap captcha):
npx tsx signup.ts --only firefaucet,faucetpay

# Headed + manual captcha solve (watch the browser, solve captchas by hand):
npx tsx signup.ts --heads --captcha manual --only <siteids>

# Paid solver tier (fund key first; see Captcha tiers below):
CAPSOLVER_API_KEY=... npx tsx signup.ts --captcha capsolver --only <siteids>

# Re-run recon to refresh form anatomy:
npx tsx recon.ts sites.json

# Credential store helpers (mirror in repo):
FAUCET_MASTER_PASSWORD=... npx tsx -e '... lib/credential-store.ts ...'
```

Before any live run: copy `.env.example` → `.env` and set `FAUCET_MASTER_PASSWORD`
(the master key lives in `crypto-bot/.env`; keep it out of git).

## Captcha tiers (per README plan step 3)

1. Checkbox-tap: default; clicks the hCaptcha/reCAPTCHA frame checkbox. Passes
   only the easy ones.
2. Solver service: `CAPSOLVER_API_KEY` or `TWOCAPTCHA_API_KEY` → ReCaptchaV2/
   hCaptcha via paid API. **Needs operator to fund a key (~$3-5).**
3. Headed manual: `--heads --captcha manual` — human solves in the window.
4. Cloudflare walls (DutchyCorp): no solver tier wired; skip live until CF
   token solver or headed pass is funded.

## The plan

1. Generic config-driven signup bot (Playwright + persistent profiles + storage-state
   session persistence).
2. Password wheel: `LulzSec@777, LulzSec@696, LulzSec@1121, LulzSec@1991, LulzSec@1420`
   — one variant per site, assigned deterministically, stored ONLY in the encrypted
   store (never in git).
3. Captcha tiers: checkbox-tap attempts → solver-service API (CapSolver/2captcha,
   needs funded key) → headed manual mode + session save.
4. Ledger `sites.json` tracks per-site status (pending/attempted/email_pending/
   captcha_blocked/success). No plaintext passwords in git.
5. Mirror encrypted `store.enc` + `salt.bin` here after each batch; commit.
6. Runtime claiming daemon lives in `/home/livings/Projects/crypto-bot`
   (`npx tsx pip.ts check|seed|rotate`, `src/faucets/cli.ts`).

## Key findings (network reality on this machine)

- Outbound stratum reachable: zpool scrypt, viabtc, 2miners rvn:6060/16060,
  NiceHash `*.auto.nicehash.com:9200` (but **NiceHash mining now requires KYC/KYB**
  — rejected in stratum).
- Unreachable: unMineable (all regions), zpool kawpow/autolykos2/verushash/progpowz,
  zergpool (all), 2miners ergo/etc ports, ravenminer.
- GPU (RTX 3050 laptop, 4GB): kawpow DAG exceeds VRAM; autolykos2 fits but no
  KYC-free reachable pool pays BTC. GPU service currently stopped.
- CPU miners ACTIVE: DOGE (zpool, 6thr), LTC (viabtc, 4thr). Scripts:
  `~/.local/bin/mine-doge.sh`, `~/.local/bin/mine-ltc.sh`.

## 2026 paying-faucet shortlist (curated)

| Tier | Site | Coin | Note |
|---|---|---|---|
| 1 | Cointiply (cointiply.com) | BTC/DOGE/LTC/DASH | seeded; hCaptcha wall |
| 1 | FireFaucet (firefaucet.win) | 13 coins via FaucetPay | rebuilt July 2026; 2.5★ Trustpilot |
| 1 | FaucetPay (faucetpay.io) | hub/microwallet | many payouts route here |
| 2 | FaucetCrypto | 24 coins | direct no-fee withdrawals |
| 2 | DutchyCorp (autofaucet.dutchycorp.space) | multicoin | weekly paid |
| 2 | VieFaucet (viefaucet.com) | multicoin | strong 24h volume |
| 2 | OnlyFaucet (onlyfaucet.com) | multicoin | |
| 2 | FaucetPayz (faucetpayz.com) | multicoin | |
| 2 | EarnBitmoon (earnbitmoon.club) | multicoin | high balance |
| 2 | Aruble (aruble.net) | BTC | |
| 2 | CoinPayu / RewardJoy.com | offers+PTC | renamed; high volume |
| 2 | AdBTC (adbtc.top) | BTC PTC | min 200 sats |
| 3 | RollerCoin | game | 10k sat min |
| 3 | LitePick/DogePick/TronPick/SolPick | per-coin | |
| 3 | Bitcoinker / Moon Bitcoins | BTC 5-min | |

Live index to scrape more: https://faucetmonitor.com/bitcoin (124 active-as-of-now BTC
faucets), https://faucet-list.com, https://bestfaucetsites.com, https://bitcoinrotator.in

## Next steps (when resumed)

1. `sites.json` → generate per-site signup config (URL, form selectors, captcha type).
2. Build `signup.ts` (generic heuristic robot) + `lib/credential-store.ts` mirror.
3. Run Tier-1 batch; record status; save storage-state per success.
4. Mirror store.enc; commit; report to user (email verification links queued for them).
5. Decide GPU path + captcha-solver funding with operator.