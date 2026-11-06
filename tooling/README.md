# tooling

Personal “zen systems” tooling: Kilo agent configs and local security-trap/hardening templates.

## Contents
- `kilo-agent/blood.md` — global Kilo primary agent (“Blood”, `#8B0000`). Install to `~/.config/kilo/agent/blood.md`.
- `security-traps/` — Garuda/desktop-oriented audit/hardening notes, user-level canary setup, auditd/fail2ban/nftables templates, localhost-only honeypot compose. **Review before running privileged commands.** Not “all known exploits”; targeted detection/hardening.

## Safety
- Canary files contain **fake** credentials/tokens by design — never replace with real secrets.
- Honeypots default to `127.0.0.1`; do not expose publicly without isolation.
- Firewall/IDS templates require review (avoid lockout). Audit rules can be noisy.
