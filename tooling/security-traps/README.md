# Kilo security traps — Garuda Linux desktop (sin-asustufdashf15fx517zcfx517zc)

**Scope / limits:** “All known exploits” cannot be trapped. This package adds *targeted* detection, hardening guidance, and low-interaction decoys for this host. No privileged changes were applied; run `sudo` commands manually after review.

## Observed state (2026-11-06)
- OS: Garuda Linux (Arch-like), kernel 6.19.6-zen1, user `sin` (wheel)
- Listeners (local/expected): KDE Connect (1716,5353), Steam (27036, local control ports), Tor SOCKS `127.0.0.1:9050`
- No public SSH/HTTP listeners detected. `ufw` present but status not retrieved without sudo; nftables installed.
- Installed: `fail2ban`, `audit` (auditd), `openssh` (client/server package present — verify `sshd` service state)

## 1) Audit & hardening plan (run/review manually)
```bash
# System/service inventory
uname -a; pacman -Q linux garuda-* openssh fail2ban audit nftables ufw 2>/dev/null
systemctl --failed; systemctl list-unit-files --state=enabled
sudo ss -tulnp

# SSH (only if you actually need it)
systemctl is-enabled --quiet sshd && sudo systemctl status sshd --no-pager
# Recommended /etc/ssh/sshd_config.d/hardening.conf:
#   PermitRootLogin no
#   PasswordAuthentication no
#   KbdInteractiveAuthentication no
#   AllowUsers sin   # or a dedicated user
#   MaxAuthTries 3
# After changes: sudo sshd -t && sudo systemctl reload sshd

# Firewall — pick ONE frontend (ufw OR nftables). Verify default deny inbound.
sudo ufw status verbose
# Safe desktop baseline (review before applying):
# sudo ufw default deny incoming; sudo ufw default allow outgoing
# sudo ufw allow 1716/tcp; sudo ufw allow 1716/udp  # KDE Connect, LAN only if desired
# sudo ufw enable

# Updates / known-vuln surface
sudo garuda-update  # or: sudo pacman -Syu
# Review: browser extensions, Electron apps, Steam, Tor config, USB devices, untrusted flatpaks/AUR
```
**High-value hardening:** full-disk encryption (already common on laptops — verify), secure boot/BIOS password, automatic security updates policy, least-privilege sudo, disable unused services, keep `sshd` off unless required.

## 2) Local detection traps (user-level + privileged sensors)
- User-level canaries: `scripts/setup-canaries.sh` (creates decoy files/tokens; no sudo).
- auditd rules template: `configs/audit.rules` — **install only after review**:
  ```bash
  sudo cp configs/audit.rules /etc/audit/rules.d/kilo-traps.rules
  sudo augenrules --load && sudo systemctl restart auditd
  sudo ausearch -k kilo_canary -ts recent
  ```
- Tripwires: monitor `~/.ssh`, `~/.gnupg`, browser profile dirs, `/etc/sudoers*`, cron, systemd user units. Consider `aide`/`rkhunter` as periodic checks (not real-time exploit traps).

## 3) Network honeypots (low interaction, **localhost-only by default**)
Files in `configs/`. Do **not** expose to the internet/LAN unless you understand the risk.
- `docker-compose.honeypots.yml`: Endlessh (SSH tarpittish banner) on `127.0.0.1:2222`, optional Cowrie/OpenCanary profiles commented. Requires Docker/Podman; none detected.
- If you enable LAN exposure, place behind strict firewall rules, isolate host/network, and never reuse real credentials.

## 4) Firewall / IDS
- `configs/nftables-trap-snippet.nft` — log/rate-limit examples; integrate into your existing nftables ruleset (do not blindly replace).
- `configs/fail2ban-jail.local` — local jails for SSH/honeypot logs; enable only for services you run:
  ```bash
  sudo cp configs/fail2ban-jail.local /etc/fail2ban/jail.d/kilo.local
  sudo systemctl enable --now fail2ban; sudo fail2ban-client status
  ```
- Consider `psad`/Suricata for deeper IDS only if you have the expertise and log volume tolerance.

## Safety notes
- Honeypots can attract scans and consume resources; localhost-only is safest for a desktop.
- Never store real secrets in canary files; use obvious fake tokens.
- Audit rules can generate noise; tune paths/keys after observing `ausearch`.
- Test firewall changes with an out-of-band recovery path (physical access). Avoid locking yourself out.