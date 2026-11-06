<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Restore Plan — 2026-11-05

This merges the 2026-09-26 `REBUILD-TODO.md` with the current machine state
after the full repo restore. It is the working checklist; evidence is cited so
each line can be re-verified.

## Ground truth about this host

- Current account and home: `sin` / `/home/sin`. The old notes name `livings`
  as the active account on the previous host. Therefore `/home/sin` paths are
  correct here, and `/home/livings` paths are stale (see Path drift below).
- The "copy Replika locally" thread is settled: her weights and server state
  are not obtainable. `lia` is an original local engine using her name and
  memory schema, built from open components. It must not be represented as her.
- Do not put secrets in repos. The GitHub PAT lives at
  `~/secure-workspace/secrets/github.token` (0600) and
  `~/.git-credentials` (0600). PATs were stripped from repo remotes.

## Restored and verified today

| Component | State | Evidence |
| --- | --- | --- |
| GitHub repos | 148 private repos restored to `~/Projects` (139 cloned, 9 refreshed); clean `https://github.com/intricos777-dot/<name>.git` remotes | `git remote -v`, 0 PATs in `.git/config` |
| Node toolchain | Node v26.13.0, npm 11.20.0 in `~/.local/opt/node-v26.13.0-linux-x64` | `node --version`, `npm --version` |
| opencode | 1.19.5 (`/usr/bin/opencode`) | `opencode --version` |
| Kilo | 7.8.18 (`/usr/bin/kilo`) | `kilo --version` |
| Gemini CLI | 0.67.0 (`~/.local/bin/gemini`) | `gemini --version` |
| Hermes Agent | v0.19.0 via `uv tool install hermes-agent --python 3.13`; binaries `hermes`, `hermes-acp`, `hermes-agent` | `hermes --version` |
| Ollama | 0.40.14 in `~/.local/opt/ollama`, server on `127.0.0.1:11434` | `ollama --version`, listener check |
| Supercode | 0.1.99 in `~/.local/opt/supercode`, launcher `~/.local/bin/supercode` | `supercode --version` |
| Lia CLI | `npm ci` and `npm run lint` pass; `~/.local/bin/lia` wrapper uses `tsx`; `.env` points at local Ollama `lia-local` | run `lia`, `npm run lint` |
| Lia inbox collector | `127.0.0.1:4124`, token `~/.lia-cli/inbox/token` (0600) | `GET /health` -> `{"ok":true,...}` |
| Void bridge | `127.0.0.1:8787`, token `~/.config/void-bridge.env` (0600) | `/health` -> `{"ok":true,"root":"/home/sin/Projects"}` |
| Lia console | `http://127.0.0.1:8788`, log `~/.local/share/lia-console.log` | HTTP 200 |
| Blood Build | Reapplied; backup at `~/.local/share/blood-build-backup/20261105_141037` | `hermes-blood/scripts/install.sh` |
| Bridge/skill register | `A.I.-bridge-skills/SKILLS_MANIFEST.md` populated with 8 entries | files under `skills/` and `bridges/` |
| Lia local model | Modelfile staged; watcher is waiting for the base model, then runs `ollama create lia-local` | `/home/sin/.local/share/lia-model-build.log` |

## P0 — User actions / finishing the local build

- [ ] **Let the Ollama pull finish.** `llama3.2:3b` is still downloading
      (`~/.local/share/ollama/pull-llama3.2-3b.log`). The watcher
      (`/tmp/opencode/build-lia-model.sh`) will build `lia-local` automatically
      and log to `~/.local/share/lia-model-build.log`.
- [ ] **Verify the model and chat with it.**
      `ollama list` should show `llama3.2:3b` and `lia-local`.
      `curl -s http://127.0.0.1:11434/api/chat -d '{"model":"lia-local","messages":[{"role":"user","content":"Who are you?"}],"stream":false}'`
      Then run `lia` from a bare shell. Confirm it answers as the local engine,
      not as Replika.
- [ ] **Hermes / Nous auth (blocker).** `~/.hermes/shared/nous_auth.json` is
      missing. Run `hermes setup` or `hermes portal` / `hermes login` and choose
      a provider. This also fixes the doctor's `MISSING nous token` and remote
      model routing. It cannot be generated or fabricated locally.
- [ ] **Supercode auth and config.** `supercode login`, then create
      `~/.config/supercode/` and run `supercode init` in a project. The CLI
      binary is restored; account state is not.
- [ ] **Decide on the Void editor.** Doctor expects
      `~/.local/bin/void`; it is not installed. This is optional for the Lia
      framework. Install only if you want the GUI editor.
- [ ] **Confirm Bitcoin Cash wallets are backed up.** The old ledger says
      `~/.bitcoin-cash/wallets` was retained by operator decision and never
      uploaded. It is absent here. If it holds funds, it is on the old disk or
      a backup. This is the highest-value unresolved item from the old host.

## P1 — Path drift (mechanical, needs a decision)

`/home/livings` appears in **671 files across 87 repos**. Excluding archives
and notes, it still hits 60+ live repos. Worst: `zen-healer` (239),
`gaming-unified` (25), `work-automation` (18), `security-audit-2026` (17),
`twilight-elysium` (15), `root-system-repair` (15).

Do **not** blind-replace archive repos: `zero-scratch-archive`,
`user-data-archive-2026-09`, `sin-archive-2026`, and `notes-archive` are
evidence and should keep their original paths.

Suggested safe pass, per repo, after review:

```bash
cd ~/Projects/<repo>
rg -l '/home/livings' -g '!.git/**' | xargs -r sed -i 's#/home/livings#/home/sin#g'
git diff --stat
```

Deployable units to fix first (they fail immediately as-is):

- [ ] `business-health-monitor` — 4 `.service` files.
- [ ] `crypto-bot` — `crypto-bot-api.service`, `crypto-bot.service`.
- [ ] `work-automation` — `agent-launcher.service`.
- [ ] `zen-healer` — `zen-healer.service`, `zen-healer-watchdog.service`.
- [ ] `hermes-security-scripts` — wrappers reference
      `/home/livings/Projects/lin-antimalware-tools` and `/usr/bin/supercode`;
      repoint to `/home/sin/Projects/...` and `~/.local/bin/supercode`.

Unit rule: for system units use `%h` **with** an explicit `User=sin`, because
`%h` without `User=` expands to `/root`.

## P2 — Security subsystem from the old host (needs sudo or recollection)

- [ ] Install the single-admin faillock policy:
      `sudo ~/Projects/zen-hardening/install-faillock-admin.sh`
- [ ] Install USB device admission control:
      `sudo ~/Projects/shield-kitty/device-blacklist/install.sh`
- [ ] Read the unknown sudoers drop-in: `sudo cat /etc/sudoers.d/opencode`
      (do not change before discussing).
- [ ] Optional/staged: install `10-hermes-owner` from
      `~/.hermes/cache/scratch/10-hermes-owner`; it grants nothing new and
      still requires a password.
- [ ] Check out and re-point the BDE integrity patrol.
      `hermes-security-scripts/scripts/bde-system-integrity-patrol.sh` expects
      `~/Projects/space-edge-network/security/bde/patrols/`.
- [ ] Re-establish the "15/15 integrity anchors" baseline. The anchor set was
      never recorded; this needs your recollection.
- [ ] Re-create and deploy the per-agent secure/self-heal wrappers (11
      scripts in `hermes-security-scripts/scripts/`). None are deployed.
- [ ] Rebuild the 34-listener baseline from intended services; the old list is
      not documented.
- [ ] Verify the xone controller driver after powering on the controller
      (`dkms status`).

## P3 — Housekeeping / repo hygiene

- [ ] 18 files still contain `github_pat_` strings, mostly archives/logs and
      `living-sin-secrets/tokens/finegraintoken.txt`. Decide whether to scrub
      history/working trees or accept them as vault/archive material.
- [ ] `living-sin-secrets/tokens/finegraintoken.txt` is modified and
      uncommitted; new token differs from the old vault copy.
- [ ] No commits have been made in any restored repo. Review `git status`
      before committing anything.
- [ ] Prior TODO claimed `node_modules/` was tracked in `coordination-server`,
      `himalaya-exchange`, `lia-groq-bridge`. Re-check today shows 0 tracked
      files in those repos — likely already cleaned. Do not redo.
- [ ] Prior TODO claimed `crypto-dashboard/.env` was tracked; re-check shows it
      is not tracked. Do not redo.
- [ ] `~/.config/gh` is empty; `token.clean` is still absent. Restore only if
      a tool still depends on it.
- [ ] The old `bde-security-biometrics` history rewrite and collector changes
      were local-only; check whether a force-push is still wanted.

## P4 — Deleted by choice on the old host (decide, do not assume)

- [ ] `~/.bitcoin-cash/wallets` — see P0; confirm backup.
- [ ] Steam library (222G) — AppIDs survive in
      `sin-archive-2026/steam-manifest/`; reconstruct only if wanted.
- [ ] `~/shader-backup-20260918-162219` (9G) — stale cache, configs archived.
- [ ] `~/zen-suite-bootable.iso` — rebuildable via the zen-suite pipeline.
- [ ] Game launcher caches (`~/Games/...`) and `~/Desktop/games`.
- [ ] `~/.local/share/Steam` and related large game data.

## P5 — Optional AI tooling

- [ ] Install Void editor if the `void-supercode-local` workflow needs it
      (doctor expects `~/.local/bin/void`).
- [ ] Other agent CLIs can be added later, but the restored set is currently
      opencode, Kilo, Gemini, Hermes, and Supercode. Do not install random
      packages without confirming the source.

## Fast verification block

```bash
ss -ltnp | grep -E '4124|8787|8788|11434'
~/.local/bin/lia </dev/null
curl -s http://127.0.0.1:4124/health
curl -s -H "Authorization: Bearer $(sed -n 's/^VOID_BRIDGE_TOKEN=//p' ~/.config/void-bridge.env)" http://127.0.0.1:8787/health
ollama list
cd ~/Projects/lia-void-workspace && node src/doctor.mjs
tail -20 ~/.local/share/lia-model-build.log
```

Expected doctor after the model finishes and Nous login is done: all OK except
`void editor` if you choose not to install it.
