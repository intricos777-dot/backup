# Repair plan — 2026-11-03

## 0. Safety rules

- The current boot is a **read-only snapshot**. Do not try to repair `/` from
  this boot; writes fail with EROFS by design.
- Boot the normal `@` subvolume before changing auth files.
- Keep `/home` intact. These logs and the repair repo live on `@home`, not on
  the snapshotted `@` root.
- Do not delete uid 0, do not remap uid 1000 to 0, and do not `chmod 777`
  `/etc/shadow`, `/etc/gshadow`, or PAM files.
- Test `sudo -v` interactively **before** applying the shadow/PAM repair.

## 1. Boot the normal root

In GRUB choose the normal Garuda entry, **not** an entry from the
`snapshots` submenu. The current boot is:

```
subvol=@/.snapshots/74/snapshot
ro=true
```

After boot, verify:

```bash
findmnt -no SOURCE,FSTYPE,OPTIONS /
# expect: ... subvol=/@ ... rw ...
btrfs property get / ro
# expect: ro=false
```

## 2. Test sudo interactively first

In a real terminal (not a non-interactive agent shell):

```bash
sudo -v
```

- If `sudo -v` succeeds, **do not** apply the shadow/PAM repair. The sudo
  failures in boot -2 were non-interactive PAM conversations; there is no
  evidence that the password hash is damaged.
- If it fails, capture the exact reason:

```bash
journalctl -b -1 -n 150 --no-pager | grep -Ei 'pam_unix|pam_faillock|sudo'
```

## 3. Get a root shell

Options, in order:

1. Root TTY: `Ctrl+Alt+F2`, log in as `livingsin`, then `su -`.
   This needs a root password.
2. Live USB + chroot, per `docs/RECOVER-ROOT.md`.
3. Existing rescue unit / root shell, if one is already available.

Do not use `pkexec` while the polkit helper is still blocked by the faillock
sandbox.

## 4. Apply the established repair (only if step 2 failed)

The host's established procedure is:

```bash
bash /home/livingsin/Projects/zen-hardening/repair-root-access.sh
bash /home/livingsin/root-access-repair.sh
```

`repair-root-access.sh`:

- creates group `shadow` (gid 42 by convention),
- `chgrp shadow` + `chmod 640` on `/etc/shadow` and `/etc/gshadow`,
- symlinks `/etc/pam.d/polkit-1` to `/usr/lib/pam.d/polkit-1`,
- checks that the `livingsin` password field is not empty.

`root-access-repair.sh`:

- creates and clears `/var/lib/faillock` and `/var/run/faillock` tallies,
- restores the known-good `faillock.conf` from
  `/home/livingsin/Projects/zen-hardening/faillock.conf`,
- keeps `livingsin` in `shield-admin`,
- runs `RECOVER-SUDO.sh`,
- removes BDE PAM lines if present and disables top-level `pam_deny` auth lines,
- runs `visudo -c`.

### Important caveat

The comments in `repair-root-access.sh` claim Arch ships
`/etc/shadow` as `640 root:shadow`, and that the missing group is the cause of
`pam_unix: auth could not identify password`. Evidence from this host does not
confirm that:

- `polkit-agent-helper-1` logs `uid=0 euid=0`, so it can read `600 root:root`.
- `sudo`, `su`, and `pkexec` are setuid root (`4755`).
- `unix_chkpwd` is `6755 root:root`.
- The confirmed polkit failure is `pam_faillock ... Read-only file system`
  from the helper sandbox, not a shadow-permission failure.

Treat the shadow/PAM changes as the host's historical repair procedure, not as
a proven fix for this incident. Test each change.

## 5. Fix the confirmed polkit/faillock sandbox failure

The helper unit has `ProtectSystem=strict` and no writable faillock path. In
the normal, writable `@` boot:

```bash
sudo mkdir -p /var/lib/faillock
sudo systemctl edit polkit-agent-helper@.service
```

Add:

```ini
[Service]
ReadWritePaths=/var/lib/faillock
```

Then:

```bash
sudo systemctl daemon-reload
```

Test with a GUI privilege prompt or:

```bash
pkexec true
```

If `faillock.conf` still has no `dir =` line, add:

```conf
dir = /var/lib/faillock
```

## 6. Verify

```bash
getent group shadow
stat -c '%a %U %G %n' /etc/shadow /etc/gshadow
sudo -v && echo SUDO_OK
pkexec true && echo PKEXEC_OK
systemctl --failed
findmnt -no SOURCE,OPTIONS /
```

Expected after a full repair: no auth errors, `ro=false`, `subvol=/@`, and no
failed units caused by EROFS.

## 7. If the normal root cannot be repaired

- Use a live USB and the chroot steps in `docs/RECOVER-ROOT.md`.
- Do not roll back to snapshot 74; it is the read-only fallback that produced
  this boot.
- `/home` (where this incident log lives) is a separate subvolume and is not
  part of `@` snapper rollbacks.

## 8. Do not do these

```bash
# never:
rm /etc/shadow
chmod 777 /etc/shadow /etc/gshadow
userdel root
usermod -o -u 0 livingsin
```
