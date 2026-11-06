<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
<!-- BEGIN opencode-secret-guard -->
# Secret handling (mandatory)

- Never print, echo, `cat`, `head`, `tail`, `grep`, `cut`, `awk`, `sed`, `strings`, `xxd`, `od`, `base64`, or otherwise emit any part of a secret, token, key, password, or credential file.
- Never place a secret in a shell command argument, URL, tool argument, commit, or chat message. Tool arguments are displayed and persisted.
- Validate secrets in memory only. Output a boolean, a length, a type label, or a SHA-256 hash — never a prefix or suffix.
- Secrets belong in KWallet or the vault repo. Do not store them as plaintext on the Desktop or in project files.
- If any secret fragment appears in tool output or a message: stop, do not repeat it, flag it for rotation, and run the scrubber after the session ends.
- Removing a leaked plaintext secret file with `rm`/`shred` is allowed. Reading it is not.
- The `opencode-secret-guard` plugin enforces this. Do not disable it unless the owner explicitly asks.
<!-- END opencode-secret-guard -->
