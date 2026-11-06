#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Apply + monitor side of the system resource optimizer.

Allocates RAM / swap / zram / VRAM sources safely and reversibly:

  status   - report current allocation (no changes). Any user.
  scan     - scan + suggestions (no changes). Any user.
  apply    - reconcile sysctl/zram/tmpfs to recommended state. Root.
  vram     - optional VRAM actions (power limit, persistence, cache prune). Root.
  undo     - remove drop-ins and restore backups made by apply. Root.
  monitor  - one-shot pressure report. Any user.
  daemon   - loop the monitor; logs to ~/.hermes/logs + stdout. Any user.

Root-requiring subcommands are meant to be run via:  sudo sysalloc apply
"""
from __future__ import annotations
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from system_optimizer import SystemOptimizer

SYSCTL_DROPIN = Path("/etc/sysctl.d/70-resource-optimizer.conf")
FSTAB = Path("/etc/fstab")
FSTAB_BACKUP = Path("/etc/fstab.bak-resource-optimizer")
LOGDIR = Path.home() / ".hermes/logs"
LOG = LOGDIR / "system-optimizer.log"

RECOMMENDED = {
    "vm.swappiness": "100",
    "vm.page-cluster": "0",
}

SWAPPINESS_BAND = (100, 180)


def optimal(key: str, value: str | None) -> bool:
    if value is None:
        return False
    if key == "vm.swappiness":
        try:
            return SWAPPINESS_BAND[0] <= int(value) <= SWAPPINESS_BAND[1]
        except ValueError:
            return False
    return value == RECOMMENDED[key]

TMPFS_SIZE = "size=2G"


def log(msg: str) -> None:
    LOGDIR.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")


def run(cmd: list[str], timeout: int = 15) -> tuple[int, str]:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return res.returncode, (res.stdout + res.stderr).strip()
    except Exception as e:
        return 1, str(e)


def sysctl_val(key: str) -> str | None:
    rc, out = run(["sysctl", "-n", key])
    return out.strip() if rc == 0 else None


def require_root() -> None:
    if os.geteuid() != 0:
        print("This subcommand needs root. Use:  sudo sysalloc <subcommand>", file=sys.stderr)
        sys.exit(2)


def parse_size(text: str) -> int:
    """Parse zramctl human sizes ('2147MB', '7.4G') to bytes."""
    m = re.match(r"([0-9.]+)([BKMG])", text or "")
    if not m:
        return 0
    v, unit = float(m.group(1)), m.group(2)
    return int(v * {"B": 1, "K": 1024, "M": 1024 ** 2, "G": 1024 ** 3}[unit])


def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.0f} {unit}"
        n /= 1024
    return f"{n:.0f} PB"


def zram_state() -> dict:
    out = {"present": False, "devices": []}
    priorities = {}
    try:
        for line in Path("/proc/swaps").read_text().splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 5:
                priorities[parts[0]] = parts[4]
    except Exception:
        pass
    rc, text = run(["zramctl", "--raw"])
    lines = text.splitlines()
    header = lines[0].split() if lines else []
    for line in lines[1:]:
        parts = line.split()
        if len(parts) < 2:
            continue
        row = {header[i]: parts[i] for i in range(min(len(header), len(parts)))}
        name = row.get("NAME", "")
        out["devices"].append({
            "name": name,
            "algorithm": row.get("ALGORITHM", ""),
            "disksize": row.get("DISKSIZE", ""),
            "data": row.get("DATA", ""),
            "compressed": row.get("COMPR", ""),
            "swap_priority": priorities.get(name),
        })
    out["present"] = bool(out["devices"])
    return out


def ram_total_bytes() -> int:
    try:
        first = Path("/proc/meminfo").read_text().splitlines()[0]
        return int(first.split()[1]) * 1024
    except Exception:
        return 0


def tmpfs_state() -> dict:
    rc, out = run(["findmnt", "-n", "-o", "SOURCE,FSTYPE,SIZE", "/tmp"])
    return {"is_tmpfs": rc == 0 and "tmpfs" in out, "detail": out.splitlines()[0] if out else "not a mount"}


def apply_sysctl(dry: bool) -> dict:
    before = {k: sysctl_val(k) for k in RECOMMENDED}
    changed = {k: before[k] for k in RECOMMENDED if not optimal(k, before.get(k))}
    if not changed:
        return {"status": "already_optimal", "before": before, "changed": []}
    if dry:
        return {"status": "would_reconcile", "before": before, "changed": changed}
    SYSCTL_DROPIN.parent.mkdir(exist_ok=True)
    lines = ["# managed by system-resource-optimizer\n"]
    for k, v in changed.items():
        lines.append(f"{k} = {v}\n")
    SYSCTL_DROPIN.write_text("".join(lines))
    rc, out = run(["sysctl", "--system"], timeout=30)
    return {"status": "applied",
            "before": before,
            "after": {k: sysctl_val(k) for k in RECOMMENDED},
            "changed": list(changed),
            "sysctl_rc": rc,
            "sysctl_out": out[:160]}


def ensure_zram(dry: bool) -> dict:
    state = zram_state()
    if not state["present"]:
        if dry:
            return {"status": "would_create", "size": "50% RAM"}
        total = ram_total_bytes()
        size = total // 2
        steps = [
            ["modprobe", "zram"],
            ["bash", "-c", f"echo {size} > /sys/block/zram0/disksize"],
            ["bash", "-c", "echo zstd > /sys/block/zram0/comp_algorithm"],
            ["mkswap", "/dev/zram0"],
            ["swapon", "-p", "100", "/dev/zram0"],
        ]
        for step in steps:
            rc, out = run(step)
            if rc != 0:
                return {"status": "failed", "step": " ".join(step), "out": out}
        return {"status": "created", "size": human(size)}
    dev = state["devices"][0]
    result = {"status": "present", "algorithm": dev["algorithm"], "swap_priority": dev["swap_priority"]}
    sysdev = dev["name"].rsplit("/", 1)[-1]
    if "zstd" not in dev["algorithm"]:
        if dry:
            result["pending"] = "comp_algorithm -> zstd"
        else:
            rc, out = run(["bash", "-c", f"echo zstd > /sys/block/{sysdev}/comp_algorithm"])
            result["algorithm"] = "zstd (applied)" if rc == 0 else f"failed: {out}"
    if dev["swap_priority"] not in ("100",):
        if dry:
            result["pending"] = "swapon -p 100"
        else:
            rc, out = run(["swapon", "-p", "100", dev["name"]])
            result["priority"] = "priority 100 (applied)" if rc == 0 else f"failed: {out}"
    return result


def ensure_tmpfs(dry: bool) -> dict:
    current = tmpfs_state()
    if current["is_tmpfs"]:
        return {"status": "already_tmpfs", "detail": current["detail"]}
    if dry:
        return {"status": "would_add_fstab_tmpfs", "size": TMPFS_SIZE}
    if not FSTAB.exists():
        return {"status": "failed", "detail": "no /etc/fstab"}
    if not FSTAB_BACKUP.exists():
        FSTAB_BACKUP.write_text(FSTAB.read_text())
    entry = f"tmpfs /tmp tmpfs rw,nosuid,nodev,nofail,{TMPFS_SIZE},mode=1777 0 0\n"
    if "tmpfs /tmp" not in FSTAB.read_text():
        FSTAB.write_text(FSTAB.read_text().rstrip("\n") + "\n" + entry)
    rc, out = run(["mount", "/tmp"])
    return {"status": "applied" if rc == 0 else "added_fstab_reboot_required",
            "mount_rc": rc, "out": out[:200]}


def nvidia_state() -> dict:
    rc, out = run(["nvidia-smi",
                   "--query-gpu=name,utilization.gpu,memory.used,memory.total,power.draw,persistence_mode",
                   "--format=csv,noheader,nounits"], timeout=8)
    if rc != 0:
        return {"present": False}
    parts = [p.strip() for p in out.split(",")]
    limits = {"current": None, "min": None, "max": None}
    rc2, out2 = run(["nvidia-smi", "-q", "-d", "POWER"], timeout=8)
    for line in out2.splitlines():
        m = re.search(r"(Current|Min|Max) Power Limit\s*:\s*([0-9.]+)", line)
        if m:
            limits[m.group(1).lower()] = float(m.group(2))
    return {
        "present": True,
        "name": parts[0],
        "util": float(parts[1]),
        "vram_used": float(parts[2]),
        "vram_total": float(parts[3]),
        "power_draw": parts[4],
        "persistence": parts[5] if len(parts) > 5 else "n/a",
        "power_limits": limits,
    }


def apply_vram(dry: bool, power_limit: int | None, persistence: bool | None, prune: bool) -> dict:
    state = nvidia_state()
    if not state["present"]:
        return {"status": "no_nvidia_gpu"}
    result = {"gpu": state["name"]}

    if persistence is not None:
        target = 1 if persistence else 0
        if dry:
            result["persistence"] = f"would set {'ON' if target else 'OFF'}"
        else:
            rc, out = run(["nvidia-smi", "-pm", str(target)])
            result["persistence"] = f"{'ok' if rc == 0 else out} -> {'ON' if target else 'OFF'}"

    if power_limit is not None:
        limits = state["power_limits"]
        if limits["min"] and limits["max"] and limits["min"] <= power_limit <= limits["max"]:
            if dry:
                result["power_limit"] = f"would set {power_limit}W (range {limits['min']:.0f}-{limits['max']:.0f})"
            else:
                rc, out = run(["nvidia-smi", "-pl", str(power_limit)])
                result["power_limit"] = f"{'ok' if rc == 0 else out} -> {power_limit}W"
        else:
            result["power_limit"] = f"rejected: {power_limit}W outside {limits['min'] or '?'}-{limits['max'] or '?'}W"

    if prune:
        cache = Path.home() / ".cache/shader-cache"
        removed = 0
        if cache.exists():
            for dxvk in cache.glob("*/dxvk"):
                for f in dxvk.rglob("*"):
                    if f.is_file():
                        if not dry:
                            f.unlink()
                        removed += 1
        result["pruned_dxvk_files"] = "would_prune" if dry else removed
    return result


def undo(dry: bool) -> dict:
    result = {}
    if SYSCTL_DROPIN.exists():
        if dry:
            result["sysctl"] = f"would remove {SYSCTL_DROPIN}"
        else:
            SYSCTL_DROPIN.unlink()
            run(["sysctl", "--system"], timeout=30)
            result["sysctl"] = f"removed {SYSCTL_DROPIN.name}, reloaded defaults"
    else:
        result["sysctl"] = "nothing to remove"
    if FSTAB_BACKUP.exists():
        if dry:
            result["fstab"] = f"would restore {FSTAB_BACKUP.name}"
        else:
            FSTAB.write_text(FSTAB_BACKUP.read_text())
            result["fstab"] = "restored from backup"
    else:
        result["fstab"] = "no fstab backup to restore"
    return result


def collect_state() -> dict:
    optimizer = SystemOptimizer(dry_run=True)
    resources = optimizer.scan()
    state = {}
    for r in resources:
        state[r.type] = {"size": r.total, "used": r.used, "free": r.free, "pct": round(r.usage_pct, 1)}
    return state


def report_status() -> int:
    state = collect_state()
    zs = zram_state()
    ts = tmpfs_state()
    vram = state.get("vram", {})
    mem = state.get("memory", {})
    print("== RESOURCE ALLOCATION ==")
    ram_line = state.get("memory", {})
    if ram_line:
        print(f"RAM:   {ram_line['size']} | used {ram_line['used']} | {ram_line['free']}")
    if zs["present"]:
        d = zs["devices"][0]
        print(f"ZRAM:  present | algo={d['algorithm']} | {d['data']} stored ({d['compressed']} compressed) | "
              f"priority={d['swap_priority']}")
    else:
        print("ZRAM:  not present")
    if vram:
        print(f"VRAM:  {vram['used']} | {vram['free']}")
    print(f"sysctl: swappiness={sysctl_val('vm.swappiness')} (optimal band {SWAPPINESS_BAND[0]}-{SWAPPINESS_BAND[1]}), "
          f"page-cluster={sysctl_val('vm.page-cluster')} (target 0)")
    print(f"/tmp:   {ts['detail']}")
    return 0


def monitor_once() -> dict:
    state = collect_state()
    warnings = []
    mem = state.get("memory", {})
    avail = mem.get("free", "").split()[0] if mem else None
    try:
        avail_val = float(avail)
        avail_unit = mem.get("free", "").split()[1].lower() if mem else ""
        avail_mb = avail_val * (1024 if "g" in avail_unit else 1)
        if avail_mb < 512:
            warnings.append(f"low RAM available: {avail_val} {avail_unit} < 512 MB")
    except Exception:
        pass
    zram = state.get("zram", {})
    if zram and zram.get("pct", 0) > 90:
        warnings.append(f"zram at {zram['pct']:.0f}% of disksize")
    if vram := state.get("vram"):
        if vram.get("pct", 0) > 90:
            warnings.append(f"VRAM at {vram['pct']:.0f}% used")
    rc, out = run(["journalctl", "-k", "-b", "--no-pager"], timeout=20)
    nvrm = out.lower().count("nvrm") if rc == 0 else 0
    if nvrm:
        warnings.append(f"{nvrm} NVRM error line(s) this boot (RAM-pressure signal; zram/swap absorbs)")
    return {"warnings": warnings, "state": state, "nvrm": nvrm}


def cmd_apply(profile: str, dry: bool) -> int:
    if not dry:
        require_root()
    out = {}
    if profile in ("balanced", "ram", "zram"):
        out["sysctl"] = apply_sysctl(dry)
        out["zram"] = ensure_zram(dry)
    if profile in ("balanced", "ram"):
        out["tmpfs"] = ensure_tmpfs(dry)
    print(json.dumps(out, indent=2, default=str))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="system-resource-optimizer (apply/monitor)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="report current allocation (no changes)")
    sub.add_parser("scan", help="scan + suggestions (no changes)")
    sub.add_parser("monitor", help="one-shot pressure report")

    daemon = sub.add_parser("daemon", help="monitor loop")
    daemon.add_argument("--interval", type=int, default=120)

    apply_p = sub.add_parser("apply", help="reconcile RAM/zram/tmpfs (root)")
    apply_p.add_argument("--profile", choices=["balanced", "ram", "zram"], default="balanced")
    apply_p.add_argument("--dry-run", action="store_true", help="show what would change")

    vram_p = sub.add_parser("vram", help="VRAM actions (root)")
    vram_p.add_argument("--power-limit", type=int, default=None)
    vram_p.add_argument("--persistence", choices=["on", "off"], default=None)
    vram_p.add_argument("--prune", action="store_true")
    vram_p.add_argument("--dry-run", action="store_true")

    undo_p = sub.add_parser("undo", help="reverse apply changes (root)")
    undo_p.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()

    if args.cmd == "status":
        return report_status()
    if args.cmd == "scan":
        optimizer = SystemOptimizer(dry_run=True)
        opts = optimizer.suggest_optimizations()
        if not opts:
            print("all targets already optimal - no actionable suggestions")
            return 0
        for o in opts:
            print(f"- {o.resource}: {o.action}  [{o.expected_gain}]")
        return 0
    if args.cmd == "monitor":
        print(json.dumps(monitor_once(), indent=2))
        return 0
    if args.cmd == "daemon":
        log("starting monitor daemon")
        while True:
            try:
                report = monitor_once()
                if report["warnings"]:
                    stamp = time.strftime("%H:%M:%S")
                    print(f"[{stamp}] " + " | ".join(report["warnings"]), flush=True)
                    for w in report["warnings"]:
                        log(f"WARN: {w}")
            except KeyboardInterrupt:
                log("daemon stopped")
                return 0
            except Exception as e:
                log(f"error: {e}")
            time.sleep(args.interval)
    if args.cmd == "apply":
        return cmd_apply(args.profile, args.dry_run)
    if args.cmd == "vram":
        if not args.dry_run:
            require_root()
        print(json.dumps(apply_vram(args.dry_run, args.power_limit,
                                    None if args.persistence is None else args.persistence == "on",
                                    args.prune), indent=2))
        return 0
    if args.cmd == "undo":
        if not args.dry_run:
            require_root()
        print(json.dumps(undo(args.dry_run), indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())