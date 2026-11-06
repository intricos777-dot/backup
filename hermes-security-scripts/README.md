<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# hermes-security-scripts

Verified security baseline for this machine, consolidated from several local
projects. Everything here was applied to a live Garuda/Arch install and checked
against runtime state on 2026-09-26.

## What "verified" means here

Every claim in this repo is meant to be checkable against the running system,
not against the file contents. That distinction came from experience: several
settings in this project were accepted without complaint, reported success, and
did something other than what was asked for. Examples that are now regression
tests in the scripts:

- `802-11-wireless.mac-address-mode` does not exist in NetworkManager 1.58, so
  `nmcli` errored and the script aborted while having already printed `[ok]`.
- `802-11-wireless.mac-address-randomization` is a flags enum, not a boolean.
  `1` means **NEVER**, not yes, so setting it disabled randomization.
- A `workstation` zone with no ports does not block anything, because firewalld
  *merges* same-name zones rather than replacing them. A file-based override
  cannot empty the allowlist.
- `firewall-cmd --state` reports `running` even while enforcing nothing. The
  real check is that `table inet firewalld` exists and the input chain
  terminates in a reject.
- `systemctl is-active fail2ban` returns 0 before jails register. Readiness has
  to be measured on the jail list.
- In `sudo` 1.9.17, `""` after a command path means "exactly one empty
  argument", not "no arguments". A rule using it parses cleanly and can never
  match a real invocation.
- Whole-tree `visudo -c` exits non-zero for unrelated pre-existing warnings, so
  gating on it can delete a perfectly valid drop-in.

So: verify behaviour, not configuration. If a script here prints `[ok]`, treat
that as evidence of nothing until an independent check confirms the runtime
value.

## Layout

    config/zen-hardening/
        bootstrap.sh                  reapply the whole baseline (--check previews)
        workstation.xml               strict firewalld zone, empty allowlist
        shield-kitty-fail2ban.local   fail2ban source; recidive bootstrap
        set-anon-identity.sh          hostname + per-network random MAC
        set-home-trusted-zone.sh      deferred secure-home profile
        apply-firewall.sh             idempotent firewall installer
        unban-self.sh                 root-gated self-ban escape hatch
        RECOVER-SUDO.sh               non-destructive sudo recovery
        install-audit-readonly.sh     scoped read-only root helpers
        install-shield-kitty-units.sh user units + linger, survives reboot
        fix-sudoers-permissions.sh    classify-then-repair sudoers modes
        99-hardening.conf             sysctl baseline
        faillock.conf, install-faillock-admin.sh, enroll-admin.sh
    scripts/shield-kitty/
        shield-kitty-watch.py         journal intrusion watcher
        shield-kitty-alert.py         desktop notifications
        device-blacklist/             udev quarantine (not installed; needs root)

## Relationship to lifsea-security-suite

`~/Projects/lifsea-security-suite` is a second consolidation created during the
same session. It **imports** `buildlog`, `zen-hardening`, `shield-kitty` and
`shield-kitty-forensics` as subdirectories.

That means the same content now exists in two places with no automated
relationship, and they will drift. Specifically:

- This repo is the one wired to the live system. `bootstrap.sh` and
  `apply-firewall.sh` are what were run against real firewalld and fail2ban.
- `lifsea-security-suite` is a newer import whose `zen-hardening` copy was taken
  at upstream `b39490a`. It does not contain the later fixes committed here
  (recover script, sudoers classifier correction, audit wrapper fixes).

Until one is declared canonical, treat changes here as needing to be mirrored
manually. Pick one and record the decision in both READMEs rather than leaving
it implicit.

## Not covered, deliberately

- **SDDM greeter brute force.** `pam-generic` needs `rhost=<IP>`; a local
  console has no IP, so there is no automated IP-ban mechanism. Mitigation is
  authentication strength, lid-closed lock, and screen-lock timeout.
- **`machine-id` and DMI strings.** Not changed. `machine-id` is unique, and
  making it ephemeral breaks services that bind to it. Renaming the host does
  not anonymise these.
- **Anonymous browsing.** The `tor` daemon runs on `127.0.0.1:9050` with no
  client. That is not anonymity. `torbrowser-launcher` is the correct tool and
  runs its own independent Tor instance; do not point a normal persistent
  browser at the system SOCKS port.
- **Ethernet MACs.** Only Wi-Fi is randomised. Wired MACs need a separate
  decision.
