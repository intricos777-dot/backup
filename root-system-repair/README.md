# Root & System Repair

Private runbooks, scripts, and incident records for repairing root access and
Linux system modules on `zero` (Garuda Linux / Arch-based).

> **Private / sensitive.** This repository contains host-specific recovery
> procedures and incident evidence. Do not make it public. Do not commit
> password hashes, tokens, keys, or credential files.

## Start here

- **Current incident:** [`incidents/2026-11-03-root-broken/README.md`](incidents/2026-11-03-root-broken/README.md)
- **Repair plan:** [`incidents/2026-11-03-root-broken/09-repair-plan.md`](incidents/2026-11-03-root-broken/09-repair-plan.md)
- **Chroot recovery:** [`docs/RECOVER-ROOT.md`](docs/RECOVER-ROOT.md)
- **Root access scripts:** [`scripts/root-access/`](scripts/root-access/)
- **System auth modules:** [`scripts/system/`](scripts/system/)

## What happened on 2026-11-03 (short version)

1. The machine is currently booted from **snapshot 74**
   (`@/.snapshots/74/snapshot`), which is **read-only** (`ro=true`). That is
   why systemd units, journald, coredumps, arpwatch, and other writes to `/`
   fail with `Read-only file system`.
2. Snapshot 74 was created 2026-10-31 15:59:53, before the incident. Falling
   back to it did not restore root access.
3. The confirmed polkit/pkexec failure is the helper sandbox:
   `pam_faillock ... Error opening the tally file ... Read-only file system`.
   `polkit-agent-helper@.service` has `ProtectSystem=strict` and no writable
   faillock path.
4. The sudo failures in the last writable boot were non-interactive/broken PAM
   conversations; `sudo -n` probes only report "a password is required". There
   is no conclusive evidence that `/etc/shadow` is corrupt.
5. The last writable boot ran `root-fleet-apply.sh`, which chmods
   `/etc/sudoers.d/*` to `0440`. The host's own `fix-sudoers-permissions.sh`
   warns that this can activate a previously ignored, unreviewed sudoers
   grant. Review `/etc/sudoers.d` as root.

Full evidence: [`incidents/2026-11-03-root-broken/evidence/`](incidents/2026-11-03-root-broken/evidence/).

## Quick recovery

1. Boot the **normal Garuda `@` entry**, not a snapshot entry.
2. Verify a writable root:
   ```bash
   findmnt -no SOURCE,OPTIONS /
   btrfs property get / ro
   ```
3. Test `sudo -v` interactively before changing auth files.
4. If polkit is still broken, add the faillock write path:
   ```bash
   sudo mkdir -p /var/lib/faillock
   sudo systemctl edit polkit-agent-helper@.service
   # [Service]
   # ReadWritePaths=/var/lib/faillock
   sudo systemctl daemon-reload
   ```
5. Only if the established repair is still needed:
   ```bash
   sudo bash scripts/root-access/repair-root-access.sh
   sudo bash scripts/root-access/root-access-repair.sh
   ```
6. Verify: `sudo -v`, `pkexec true`, `systemctl --failed`.

Read the full plan and caveats before running anything:
[`09-repair-plan.md`](incidents/2026-11-03-root-broken/09-repair-plan.md).

## Layout

```
.
├── README.md
├── LICENSE
├── configs/
│   └── faillock.conf
├── docs/
│   └── RECOVER-ROOT.md
├── incidents/
│   └── 2026-11-03-root-broken/
│       ├── README.md
│       ├── 08-session-and-sources.md
│       ├── 09-repair-plan.md
│       ├── evidence/
│       └── artifacts/
└── scripts/
    ├── root-access/
    │   ├── repair-root-access.sh
    │   ├── root-access-repair.sh
    │   ├── recover-root-chroot.sh
    │   └── RECOVER-SUDO.sh
    └── system/
        ├── fix-sudoers-permissions.sh
        ├── deploy-faillock-admin.sh
        ├── install-faillock-admin.sh
        ├── unban-self.sh
        └── kernel-healer.sh
```

## Important caveats

- **The shadow-group theory is not confirmed for this incident.** The
  `repair-root-access.sh` comments say Arch ships `/etc/shadow` as
  `640 root:shadow`, but the observed polkit helper runs as `uid=0`, sudo is
  setuid root, and `unix_chkpwd` is `6755 root:root`. The confirmed polkit
  failure is faillock EROFS under the helper sandbox. Test first.
- **Do not blindly chmod sudoers files.** `root-fleet-apply.sh` did exactly
  that; `fix-sudoers-permissions.sh` explains why it is dangerous.
- **Do not repair from the read-only snapshot boot.** Boot normal `@` first.
- **Never** delete uid 0, remap uid 1000 to 0, or `chmod 777` auth files.
- Logs and this repository are under `/home` (`@home`), which is separate from
  the snapshotted `@` root, so they survive a snapper rollback/restore and a
  reboot.

## Secret policy

- No password hashes, tokens, keys, or credential files are committed.
- `/etc/shadow` and `/etc/gshadow` are inspected by metadata only.
- Raw agent session databases are referenced by path, not copied.
- The evidence files were pattern-scanned for common credential formats before
  commit.
- `.gitignore` excludes `.env`, `secrets/`, private keys, databases, and logs.

## License

See [`LICENSE`](LICENSE). The scripts carry the Living Sin Proprietary License
(LSPL-1.0) header.
