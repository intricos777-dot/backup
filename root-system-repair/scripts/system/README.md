# System repair modules

Review each script before running it as root. These are host-specific.

| Script | Purpose |
|---|---|
| `fix-sudoers-permissions.sh` | Fix sudoers permission warnings **without** silently activating an unreviewed `NOPASSWD` grant. |
| `deploy-faillock-admin.sh` | Deploy the `shield-admin` faillock exemption for `livingsin` in a safe order, with verification. |
| `install-faillock-admin.sh` | Apply/uninstall the single-admin faillock policy and enrollment lock. |
| `unban-self.sh` | Clear fail2ban bans against the current machine's own addresses. |
| `kernel-healer.sh` | Detect packaged system-file tampering with `pacman -Qkk` and reinstall the signed package instead of restoring stale backups. |

For faillock configuration, see [`../../configs/faillock.conf`](../../configs/faillock.conf).
For root/chroot recovery, see [`../../docs/RECOVER-ROOT.md`](../../docs/RECOVER-ROOT.md)
and [`../root-access/`](../root-access/).
