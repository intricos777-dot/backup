# Incident 2026-11-03 — read-only snapshot root + authentication failures

**Host:** `zero` — Garuda Linux / Arch-based, kernel `7.2.11-zen1-1-zen`  
**Captured:** 2026-11-03 13:16–13:25 PST  
**Status:** diagnosed; repair **not applied** (no root access in the current boot)  
**Log location:** `/home/livingsin/incident-logs/2026-11-03-root-broken/`

These logs are on the `@home` Btrfs subvolume (`/home`, `subvolid=257`), which is
separate from the snapshotted `@` root. They survive a snapper rollback/restore
and a reboot. They do **not** survive reformatting or deleting `/home`.

## TL;DR

1. **The current root filesystem is not corrupt — it is a read-only snapshot.**
   Boot 0 is running `@/.snapshots/74/snapshot` (`subvolid=337`) with
   `ro=true`. Every write to `/` fails with `Read-only file system`; that
   explains the failed systemd units and the journal/catalog/coredump errors.
2. **There are two separate authentication problems:**
   - **polkit/pkexec:** `polkit-agent-helper-1` runs under
     `ProtectSystem=strict` and has no `ReadWritePaths` for the faillock
     tally. `pam_faillock` therefore reports
     `Error opening the tally file for livingsin: Read-only file system`.
     This happens even when the root filesystem itself is writable.
   - **sudo:** the 12:38 attempts were non-interactive/broken PAM
     conversations (`conversation failed`); later `sudo -n` probes only
     report `a password is required`. There is **no conclusive evidence**
     that the password hash or `/etc/shadow` is corrupt. The interactive
     `pam_unix` failure at 12:51:55 is a single authentication mismatch.
3. **Snapshot 74 predates the incident:** it was created 2026-10-31
   15:59:53 (post-`pacman -S ollama`). Falling back to it did not restore
   root access, and it made `/` read-only.
4. **The visible change in the last writable boot** was
   `root-fleet-apply.sh`, started with sudo at 12:37:53. That script does
   **not** modify `/etc/shadow`, `/etc/group`, or PAM. It does change the
   faillock directory/config, sudoers.d modes, SSH config, the user@1000
   systemd override, `pacman.conf`, attempts `pacman -S archiso` (the
   transaction never started), runs the shield-kitty installer, patches
   arpwatch docs, and starts a btrfs scrub. The exact trigger of the sudo
   failures is not proven.
5. **Sudoers activation risk:** the `chmod 0440` on
   `/etc/sudoers.d/{editor,insults,pwfeedback,opencode}` can activate files
   sudo was previously ignoring. The host's own `fix-sudoers-permissions.sh`
   warns this can expose an unreviewed `NOPASSWD` grant. The directory is not
   readable as `livingsin`; review it as root before trusting sudo.

## Boot timeline

| Boot | Window (PST) | Root | Notes |
|---|---|---|---|
| -2 | 12:27:57–13:06:32 | normal `@`, `rw` | `root-fleet-apply.sh` at 12:37:53; sudo auth failures 12:38:32+; polkit faillock EROFS 12:39:54+; user poweroff 13:06:22 |
| -1 | 13:07:12–13:07:20 | normal `@`, `rw` | 8-second boot; short power-key presses; no repair performed |
| 0 | 13:08:10– | snapshot 74, `ro=true` | current session; systemd writes fail EROFS |

Kernel command lines:

- Boot -2 / -1: `BOOT_IMAGE=/@/boot/vmlinuz-linux-zen ... rw rootflags=subvol=@ ...`
- Boot 0: `BOOT_IMAGE=/@/.snapshots/74/snapshot/boot/vmlinuz-linux-zen ... rootflags=defaults,noatime,compress=zstd,subvol=@/.snapshots/74/snapshot`

## Evidence

### Read-only snapshot

```
findmnt -no SOURCE,FSTYPE,OPTIONS,TARGET /
/dev/mapper/luks-fa71b567-8be7-41c8-bd12-23873e022fc2[/@/.snapshots/74/snapshot] btrfs rw,...,subvolid=337,subvol=/@/.snapshots/74/snapshot /

btrfs property get / ro
ro=true
```

### Authentication state (snapshot 74)

```
getent group shadow                  -> exit 2 (group absent)
/etc/passwd, /etc/group              -> 644 root:root
/etc/shadow, /etc/gshadow            -> 600 root:root
/etc/pam.d/polkit-1                  -> missing
/usr/lib/pam.d/polkit-1              -> present
/var/lib/faillock                    -> missing
faillock.conf: admin_group = shield-admin, deny = 10, unlock_time = 30, no dir =
groups livingsin                     -> livingsin wheel input lp video realtime shield-admin
passwd -S livingsin                  -> P (password set; last change 2026-10-24)
sudo, su, pkexec                     -> 4755 root:root
polkit-agent-helper-1                -> 755 root:root (service runs as uid 0)
unix_chkpwd                          -> 6755 root:root
```

`polkit-agent-helper@.service` hardening includes:

```
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
RestrictSUIDSGID=yes
```

### Suspect change: root-fleet-apply.sh

- Started: `sudo[8058]: livingsin : TTY=pts/1 ; ... COMMAND=/usr/bin/bash /home/livingsin/root-fleet-apply.sh`
- Session opened 12:37:53, closed 12:37:54.
- `pacman.log` at 12:37:53: `Running 'pacman -S --needed --noconfirm archiso'` — **no transaction started**.
- Script actions: sudoers.d modes (0750→0440), `mkdir /var/lib/faillock` + append
  `dir = /var/lib/faillock`, `groupadd plugdev`, `/boot/efi` 0755, SSH
  `PasswordAuthentication no`, user@1000 cgroup override, `[community]` repo,
  archiso attempt, shield-kitty install, arpwatch Documentation paths, btrfs scrub.
- It does **not** touch `/etc/shadow`, `/etc/group`, or `/etc/pam.d`.

### Sudoers activation risk

`root-fleet-apply.sh` runs `chmod 0440` on
`/etc/sudoers.d/{editor,insults,pwfeedback,opencode}`. The host's own
`fix-sudoers-permissions.sh` warns that this is unsafe:

> sudo ignores a sudoers file whose permissions are too open ... The tempting
> fix is to chmod every offender to 0440. That silences the warning, but it
> also makes sudo start HONOURING files it was previously ignoring. If one of
> those files contains a NOPASSWD rule, the chmod does not fix anything -- it
> activates passwordless root and hides the evidence.

`/etc/sudoers.d` is not readable as `livingsin` (permission denied), so the
contents of those files could not be reviewed in this session. Review them as
root before relying on sudo:

```bash
ls -la /etc/sudoers.d
grep -RInE 'NOPASSWD|targetpw|rootpw|!authenticate' /etc/sudoers /etc/sudoers.d
visudo -c
```

If the newly activated file was not intended to be active, restore its
previous mode (likely `0750`) or remove the unreviewed grant. Do not leave an
unreviewed `NOPASSWD` rule active.

### Authentication failures in boot -2

```
12:38:32–12:38:44  sudo[9080..]: pam_unix(sudo:auth): conversation failed
                                  pam_unix(sudo:auth): auth could not identify password for [livingsin]
12:39:54–12:40:06  polkit-agent-helper-1: pam_faillock(polkit-1:auth):
                                  Error opening the tally file for livingsin: Read-only file system
12:41:16, 12:42:07, 12:48:56, 12:57:09, 12:57:21
                                  sudo[.]: livingsin : a password is required
12:51:55           polkit-agent-helper-1: pam_unix(polkit-1:auth): authentication failure
```

The polkit helper logs `uid=0 euid=0`, so the 600 `root:root` shadow mode is
not what blocks polkit; the helper sandbox is.

## What to do next

See `09-repair-plan.md`. In short:

1. Boot the normal `@` entry from GRUB (not a snapshot entry) and verify
   `findmnt -no SOURCE,OPTIONS /` shows `subvol=/@` without `ro`.
2. Get a root shell (root TTY or live-USB chroot) and test `sudo -v`
   interactively **before** changing shadow/PAM files.
3. If polkit still fails, add the faillock write path to the helper sandbox:
   `systemctl edit polkit-agent-helper@.service` →
   `[Service]` / `ReadWritePaths=/var/lib/faillock`, then `daemon-reload`.
4. Only then, if the established repair is still required, run
   `scripts/root-access/repair-root-access.sh` and
   `scripts/root-access/root-access-repair.sh`.
5. Do **not** delete uid 0, remap uid 1000 to root, or chmod 777 auth files.

## Files

- `evidence/01-current-boot.txt` — mount/property/failed units/boot 0 errors
- `evidence/02-boot-history.txt` — boot list, cmdlines, key boot -2 events, boot -1 journal
- `evidence/03-root-auth-state.txt` — shadow/group/PAM/faillock/sudo probe metadata
- `evidence/04-grub-and-snapshots.txt` — GRUB snapshot menu, fstab, snapper config, /boot
- `evidence/05-pacman-log-excerpt.txt` — snapshot 74 creation and Nov 3 archiso attempt
- `evidence/06-pam-and-helpers.txt` — PAM stacks, helper modes, password status, groups
- `evidence/07-suspect-script-actions.txt` — root-fleet-apply.sh header/actions/checksum
- `artifacts/` — copies of the suspect and repair scripts as found
