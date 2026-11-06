# Root access recovery

Run only as uid 0, from a root TTY or a live-USB chroot. See
[`../../docs/RECOVER-ROOT.md`](../../docs/RECOVER-ROOT.md).

| Script | Purpose |
|---|---|
| `repair-root-access.sh` | Creates the `shadow` group, sets `/etc/shadow` and `/etc/gshadow` to `640 root:shadow`, symlinks `/etc/pam.d/polkit-1`, and checks the password field. |
| `root-access-repair.sh` | Clears faillock tallies, restores the known-good `faillock.conf`, keeps `livingsin` in `shield-admin`, runs `RECOVER-SUDO.sh`, removes BDE PAM lines / top-level `pam_deny`, and validates sudoers. |
| `recover-root-chroot.sh` | Live-USB/chroot recovery helper. |
| `RECOVER-SUDO.sh` | Sudo/sudoers recovery helper used by `root-access-repair.sh`. |

**Caveat:** the shadow-group rationale in `repair-root-access.sh` is not
confirmed by the 2026-11-03 incident evidence. Test interactive `sudo -v`
before applying. See
[`../../incidents/2026-11-03-root-broken/09-repair-plan.md`](../../incidents/2026-11-03-root-broken/09-repair-plan.md).
