<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Runtime

Full boot sequence for the Q Debug VM:

```bash
# 1. build OS disk + cloud-init seed (one time)
vm/build.sh

# 2. boot the VM (portal auto-deployed by cloud-init)
scripts/run.sh
```

## Access
- Portal: `http://localhost:8080`  — debug mode: `http://localhost:8080?q=debug`
- SSH: `ssh -p 2222 quser@localhost` (password: `qdebug`)

## Runtime layout
- Disk image: `~/.local/share/qemu/q-debug-vm.img` (20G qcow2, backed by the Ubuntu minimal cloud image)
- Seed: `~/.local/share/qemu/q-debug-seed.iso` (NoCloud: user-data + meta-data)
- 9p share: `web-debug/` mounted inside the VM at `/mnt/host/share` (readonly) — the portal files are deployed from here to `/opt/q-debug/web-debug`
- Portal service: `q-debug.service` (python http.server :8080 inside VM, forwarded via user-mode networking)

## Troubleshooting
- `qemu-system-x86_64` must run with KVM (`/dev/kvm` present).
- If the portal does not come up: `ssh -p 2222 quser@localhost` → `systemctl status q-debug.service` → `journalctl -u q-debug -b`.
- Changes to `web-debug/index.html` on the host are picked up on the next boot (or re-run provision inside the VM).
