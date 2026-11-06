<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# System Audit Report — Garuda Linux
**Date:** 2026-09-12 | **Kernel:** 7.2.4-zen2-1-zen | **Host:** sin-asustufdashf15fx517zcfx517zc

## 🔴 CRITICAL

### 1. Disk / 89% full (412G/468G btrfs, 56G left)
- BTRFS performance degrades sharply past 80%
- Action: `sudo pacman -Sc`, clean `~/.local/share/Trash`, old kernels

### 2. Firewalld rich rules blocking KDE Connect + unknown source
- `DROP port 1716 tcp+udp` — blocks your own KDE Connect
- `DROP source 192.168.1.153` — someone blocked an IP
- `DROP MAC 80:38:FB:57:90:DB` — MAC-level blacklist
- Zone: public, target DROP, interfaces: enp0s20f0u4 + wlo1
- Allowed: dhcp, dhcpv6-client, dns, http, https, mdns, ntp, ssh, wireguard

### 3. bde-daemon.py running as root from user venv
- Path: `/opt/bde/daemon/` (root-owned)
- Binary: `/home/livings/workspace/bde-security-biometrics/.venv/bin/python`
- Modules: bde-daemon.py (socket server), bde-sensor.py (audio capture), bde-touchpad.py (touch signatures)
- Binds to `/run/user/1000/bde-daemon.sock`
- Runs as root despite user-owned venv — privilege mismatch

## 🟡 WARNINGS

### 4. Unknown UDP socket 0.0.0.0:33897
- No owning PID, unregistered port
- Kernel-level or orphaned — monitor for activity

### 5. DHCP option 15 error
- `.home` is not a valid DNS domain — rogue DHCP option from ISP/router

### 6. 99-zen-network-coordinator dispatcher failing
- Crashes on enp0s20f0u4 up-events (exit 1)

### 7. Dual default routes
- wlo1 metric 600 via 10.128.128.128 (Tailscale DNS)
- enp0s20f0u4 metric 20100 via 192.168.0.1

### 8. Tailscale0 no IPv4
- Tun interface up but no address — Tailscale broken or not connected

### 9. auditd running, zero rules loaded
- Detection gap — load rules from `~/.config/audit/rules.d/security.rules`

### 10. plocate-updatedb failed
- Permission denied on `/var/lib/plocate/` — stale locate DB

### 11. Waydroid cgroup failures
- Read-only filesystem errors in journal (expected in container)

## ✅ CLEAN
- No orphaned packages
- No SSH brute force, no sudo escalation events
- SUID set standard (passwd, su, sudo, mount, etc.)
- Foreign AUR: cpuminer + zen-suite (known/intentional)
- Docker inactive (no containers, empty iptables DOCKER chain)
- No config parse errors in systemd/NetworkManager
- No unknown listening TCP services besides expected ones

## LISTENERS (expected)
- tor SOCKS 9050, dnscrypt-proxy 9040, node 4123, kdeconnectd 1716, SRBMiner API 21550

## RECOMMENDED ACTIONS (priority order)
1. Free disk space (clean pacman cache, trash, old kernels)
2. Review firewalld rich rules — remove the 1716 DROP if you need KDE Connect
3. Investigate bde-daemon.py root-owned execution — either fix perms or remove
4. Load auditd rules
5. Investigate UDP 33897 if it persists