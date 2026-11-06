<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Q Debug VM

QEMU virtual machine with a built-in HTML/code debugging interface.

## Access
- Boot VM with `scripts/run.sh`
- Open `http://localhost:8080`
- Enable debug mode: `http://localhost:8080?q=debug`

## Layout
- `vm/` — QEMU disk image, cloud-init, kernel
- `web-debug/` — HTML/JS debugging portal served inside VM
- `scripts/` — run, build, and provisioning scripts
- `docs/` — network, SSH, debug interface docs
