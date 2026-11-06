# Patch Flag — Agent Secret Handling (Partial PAT Prefix)

- Date: 2026-10-24
- Status: PATCHED — zen-hardening 1a46287 (session scrub pending)
- Component: opencode agent shell tool / session transcript
- Severity: LOW (fragment unusable alone; credential rotated or pending rotation)
- Repo note: GitHub Issues are disabled on this vault, so this file is the patch flag.

## What happened
While storing a newly supplied GitHub token, the agent ran a shell format check that printed the first 11 characters of the token file. The fragment appeared in tool output and was persisted in the opencode session database. The full token was not printed in that step.

Earlier in the same session, and before the owner gave a no-print instruction, `cat` was run on the token file and exposed the previous full token. The owner had already started rotating that credential.

## Root cause
- The agent used `cut -c1-11` on a secret file to identify token type instead of validating the format in memory and printing only a classification or hash.
- No secret-redaction layer exists between bash stdout and rendered/persisted tool results.
- The token was stored as a plaintext file on the Desktop and was directly readable by the agent.

## Evidence / exposure surface
- Fragment is present in `~/.local/share/opencode/opencode.db` and `opencode.db-wal` (dry-run 2026-10-24: 11 rows / 17 values; 0 files).
- The new token was cached in KWallet (`tokens/github_pat_intricos777-dot`) and stored in `tokens/classictoken.txt` (commit 04e7a85); hash round-trip verified.
- Desktop token file was shredded after secure caching.

## Impact
- An 11-character prefix cannot authenticate by itself.
- Residual secret material remains in the local session database/WAL and should be scrubbed.
- If the owner wants zero exposure, rotate the credential again and update KWallet + vault.

## Patch
- Repo: `zen-hardening/opencode-secret-guard/` commit 1a46287.
- Installed locally: `~/.config/opencode/plugin/secret-guard.js` and `~/.config/opencode/AGENTS.md`; restart opencode to load.
- Scrub command after quitting opencode: `scrub-opencode-db.py --from-kwallet github_pat_intricos777-dot --prefixes 11 --apply`.

## Patch checklist
- [x] Agent rule: never pass secret files to commands that emit any portion of their contents; validate in memory and output only type/boolean/SHA-256.
- [x] Pre-tool guard blocks tool access to secret paths (`token*.txt`, `*.env`, `*secret*`, key files), except destructive removal.
- [x] Output redaction for GitHub PAT patterns and common secret formats before tool results are rendered or persisted.
- [ ] After the live session ends, purge the 11-character fragment from the opencode session DB/WAL and verify zero matches.
- [x] Regression test with a synthetic token that must never appear in tool output or logs.
- [x] Keep secrets only in KWallet/vault; no plaintext Desktop storage.
- [ ] Consider upstream report to opencode for built-in secret redaction.

## Verification
- Session DB/WAL scan prints counts only, never matched text.
- KWallet entry and vault file hash match.
- Desktop token file is absent.
- Dry-run found 11 database rows / 17 values containing the full token or 11-char prefix; apply is pending because the live session must be stopped first.
