# Systems Security Audit — Zero (Garuda Linux)

- Host: Zero / Garuda Linux (Arch-based, rolling)
- Kernel: 6.19.6-zen1-1-zen (x86_64)
- Audit time: Wed Oct 21 2026, ~16:36 PDT
- Uptime since last boot: 15:28 today
- Auditor: read-only checks performed as `livingsin` (uid 1000, member of `wheel`)

## 1. Attack Surface / Intrusion Points Review

| Point | State | Risk | Notes |
|---|---|---|---|
| SSH (sshd) | disabled + inactive, no `~/.ssh`, no authorized_keys | NONE | No remote shell exposure |
| Listening TCP | only kdeconnectd on :::1716 | LOW | LAN-local file/remote-control channel; known abuse surface on hostile LANs |
| Listening UDP | mDNS :::5353 (Avahi), kdeconnectd :::1716 | LOW | Standard discovery/CHROMECAST-adjacent traffic |
| User crontab | empty | NONE | |
| /etc/cron.{d,daily,weekly,monthly} | empty | NONE | |
| systemd timers | 11, all stock (snapper, shadow, man-db, logrotate, btrfs-*, keyring-wkd) | NONE | |
| at jobs | none | NONE | |
| Accounts w/ shells | root (locked-usage), git (git-shell — restricted), livingsin | NONE | git-shell can only run git commands |
| sudoers | no broad grants active; sudo requires password (NOPASSWD not set) | OK | My iptables/nft checks were rejected for password — correct behavior |
| SUID binaries | 24 found, all owned by legit installed packages (sudo, pkexec, krb5, electron39/43, nvidia-utils, openssh, dbus, Xorg.wrap, etc.) | NONE | No rogue/orphan SUID files |
| World-writable files (home/tmp/var-tmp/opt/srv) | zero | NONE | |
| /etc files writable by user | zero | NONE | |
| Running processes | plasma session, opencode, wires/pipewire, root kernel threads only | NONE | No rogue long-running daemons |

## 2. Exploitation Evidence in Logs (today)

Checked: journalctl (system+user), w/last/wtmp, lastlog, faillog, pacman.log.

- **No authentication failures recorded** for any user (pam/sddm/sudo/polkit).
- **No failed sudo attempts** other than my own audit commands (`iptables -S`, `nft list ruleset` — rejected for password at 16:36:44, expected).
- **No remote logins.** All sessions are local (tty1/pts on display :1).
- **No SSH events** (daemon never ran).
- **No brute-force / btmp / faillog entries.**
- Only root-level executions: `pkexec snapper-tools find-old` (legit boot-time snapshot tool, launched from own session) — normal.
- One **unrelated local event:** Plasma/KWin compositor crash at ~16:30 (session re-login); core dumps from kwin/plasma/firedragon — stability bug, not a security incident.
- Packages installed today: steam + deps at 15:54 by the user (normal).

**Conclusion: no evidence of exploitation at any intrusion point.**

## 3. Local Findings Checklist

| Finding | Severity | Status |
|---|---|---|
| Firewall inactive (ufw/firewalld/nftables all inactive) | MEDIUM | Open finding — LAN peers can initiate connections to local services |
| Ports 1716 (KDE Connect) + 5353 (mDNS) listening | LOW | Open finding — kdeconnectd historically has LAN attack surface |
| `arch-audit` not installed (vulnerable-package check) | LOW | Recommended install |
| Plasma compositor crash at 16:30 | INFO | Non-security; stability issue |

## 4. Recommendations

1. Enable a firewall to restrict LAN access to ports 1716/5353 (or disable KDE Connect discovery when untrusted networks are in use, if present).
2. Install `arch-audit` to get daily alerts on vulnerable installed packages.
3. 0 upgradable packages currently — system is fully patched as of this audit.
4. Keep SUID inventory under watch: compare `find / -xdev -perm -4000` output monthly against this baseline.

## 5. Artifacts

- Audit performed live today; baseline output captured in this report.
- Local machine is not a git repo — repo initialization and push are pending confirmation of target remote.
