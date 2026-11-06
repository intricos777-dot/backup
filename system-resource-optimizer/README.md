<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# system-resource-optimizer

Detects how RAM, swap, zram and VRAM are currently allocated and reconciles
them toward a safe, reversible target. Goal: keep the 7.4 GB RAM machine
responsive by making zram the primary pressure absorber (zstd, priority 100),
the 32 GB swapfile the last-resort overflow, and the RTX 3050's 4 GB VRAM
exclusive to games.

Design rules: every change is reversible, idempotent, and only touches things
that are actually off-target (most of the current machine is already optimal).

## Commands (via the `sysalloc` wrapper)

| command | root? | effect |
|---|---|---|
| `sysalloc status` | no | current allocation landscape (RAM/zram/VRAM/sysctl/tmpfs) |
| `sysalloc monitor` | no | one-shot pressure report (RAM/zram/VRAM/NVRM) |
| `sysalloc daemon` | no | monitor loop (runs as user systemd service) |
| `sysalloc apply` | **yes** | reconcile sysctl + zram + tmpfs to recommended state |
| `sysalloc apply --dry-run` | no | show what apply would change without touching anything |
| `sysalloc vram --power-limit 55` | **yes** | cap dGPU power (validated against 1-75 W range) |
| `sysalloc vram --persistence on/off` | **yes** | toggle NVIDIA persistence mode |
| `sysalloc vram --prune` | **yes** | free VRAM by clearing DXVK shader caches |
| `sysalloc undo` | **yes** | remove sysctl drop-in + restore fstab backup |

## Targets

- `vm.swappiness` in the zram band 100-180; `vm.page-cluster=0` (no swap readahead).
- zram: zstd compression, swap priority 100 (primary). Created at 50% RAM if missing.
- `/tmp` on tmpfs (already 3.7 G here) — only touched if not already tmpfs.
- VRAM: verified power-limit changes, persistence toggle, cache prune.

## Install

```
bash setup.sh                 # user monitor daemon
sudo sysalloc apply           # reconcile allocations (dry-run first: --dry-run)
```

## Layout

- `system_optimizer.py` — resource scan + suggestions (no changes ever).
- `auto_optimizer.py` — apply/monitor/undo logic.
- `setup.sh` — user systemd unit for the monitor daemon.

Private repository. (c) 2026 intricos777-dot.