<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# opencode-secret-guard

Defense-in-depth for agent secret handling. It prevents the agent from asking a
tool to read a secret file, blocks tool arguments that contain credentials,
redacts credential patterns from tool output and completed assistant text, and
provides a scrubber for leaked values already persisted in opencode state.

This is the patch for `living-sin-secrets/audits/agent-secret-exposure-2026-10-24.md`.

## Install

```sh
./install.sh
```

It installs:

- `~/.config/opencode/plugin/secret-guard.js`
- `~/.config/opencode/AGENTS.md` (appended with markers if a file already exists)

Quit and restart opencode to load the plugin. Existing files are backed up under
`~/.config/opencode/.secret-guard-backup/<timestamp>/`.

Temporary bypass:

```sh
OPENCODE_SECRET_GUARD=off opencode
```

## What is blocked

- `read`/`grep` calls whose path/pattern targets token, `.env`, key, credential,
  or `secret.*` files.
- `bash` commands that target those files. Only `rm`/`shred`/`unlink`/`truncate`
  are allowed so a leaked plaintext file can be destroyed.
- Any tool call whose arguments contain a full credential pattern (GitHub PATs,
  AWS keys, Anthropic/OpenAI keys, Slack tokens, private keys, bearer tokens).

## What is redacted

- Tool output, tool title, and tool metadata before rendering/persisting.
- Completed assistant text.
- Permission prompts that contain a secret value or secret path.
- Patterns: GitHub `ghp_`/`github_pat_`, `sk-ant-`, `sk-proj-`, Slack, AWS,
  Google API keys, PEM private key blocks, `Authorization: Bearer`, and
  `token|secret|password|api_key` assignments.

## Scrub existing state

Run this **after quitting opencode**:

```sh
# derive the full value and the 11-char prefix from KWallet
./scrub-opencode-db.py --from-kwallet github_pat_intricos777-dot --prefixes 11 --apply

# or supply known leaked values/fragments, one per line
./scrub-opencode-db.py --needle-file ~/.config/secret-watch/leaked-values.txt --apply

# or find full credential patterns without knowing the value
./scrub-opencode-db.py --scan-patterns --apply
```

Dry-run is the default and prints counts only. The scrubber refuses to write
while `opencode` is running unless `--force` is used (unsafe). It uses
`secure_delete`, checkpoints and truncates the WAL, vacuums the database, then
re-scans and reports residual matches.

## Test

```sh
./test-secret-guard.sh
```

The test suite uses synthetic credentials only. It validates the pattern set,
plugin hook wiring, secret-path filter, installer syntax, scrubber dry-run, and
scrubber apply/verify against a temporary SQLite database.

## Limitations

- Regex-based; base64/hex-encoded or split secrets are not detected.
- KWallet/DBus access is used only by the scrubber, not the runtime plugin.
- A running opencode process can write the fragment back after a scrub; quit it
  first.
- Filesystem snapshots/COW copies may retain old bytes after deletion; rotate
  the credential if the exposure matters.
