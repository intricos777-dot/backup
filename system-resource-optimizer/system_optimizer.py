#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""System resource optimizer for Linux.

Scans RAM / swap / zram / VRAM / CPU / disk, reports the current allocation
landscape, and suggests safe, reversible optimizations. Apply logic lives in
auto_optimizer.py.
"""
from __future__ import annotations
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class Resource:
    name: str
    type: str
    total: str
    used: str
    free: str
    usage_pct: float
    optimization_potential: str
    safe_to_optimize: bool
    detail: Dict[str, Any] = None


@dataclass
class Optimization:
    resource: str
    action: str
    expected_gain: str
    reversible: bool
    applied: bool = False
    command: str = ""


def parse_zramctl() -> List[Dict[str, str]]:
    """Raw zramctl rows, header-mapped."""
    out = []
    try:
        res = subprocess.run(["zramctl", "--raw"], capture_output=True, text=True, timeout=5)
        lines = res.stdout.strip().splitlines()
        if not lines:
            return out
        header = lines[0].split()
        for line in lines[1:]:
            parts = line.split()
            row = {header[i]: parts[i] for i in range(min(len(header), len(parts)))}
            out.append({"name": row.get("NAME", ""),
                        "algorithm": row.get("ALGORITHM", ""),
                        "disksize": row.get("DISKSIZE", ""),
                        "data": row.get("DATA", ""),
                        "compressed": row.get("COMPR", "")})
    except Exception:
        pass
    return out


def zram_mem_used(name: str) -> int | None:
    """Actual compressed memory footprint in bytes from zram mm_stat."""
    sysdev = name.rsplit("/", 1)[-1]
    try:
        stat = Path(f"/sys/block/{sysdev}/mm_stat").read_text().split()
        if len(stat) >= 2:
            return int(stat[1])
    except Exception:
        pass
    return None


def human(n: float) -> str:
    if n >= 1024 ** 3:
        return f"{n / 1024 ** 3:.1f} GB"
    if n >= 1024 ** 2:
        return f"{n / 1024 ** 2:.0f} MB"
    return f"{n / 1024:.0f} KB"


def clamp_text_size(s: str) -> str:
    """'2147MB' / '7.4G' -> 'KiB' integers we can compare."""
    m = re.match(r"([0-9.]+)([BKMG])", s)
    if not m:
        return s
    v, unit = float(m.group(1)), m.group(2)
    size = v * {"B": 1, "K": 1024, "M": 1024 ** 2, "G": 1024 ** 3}[unit]
    return str(int(size))


class SystemOptimizer:
    def __init__(self, dry_run: bool = True):
        self.dry_run = dry_run
        self.resources: List[Resource] = []
        self.optimizations: List[Optimization] = []

    def detect_gpu_resources(self) -> List[Resource]:
        resources = []
        if Path("/dev/dri/renderD128").exists() or Path("/dev/dri/card1").exists():
            resources.append(Resource(
                name="Intel UHD Graphics (iGPU)",
                type="gpu",
                total="Integrated Alder Lake-P GT1",
                used="Display/compositing",
                free="Video encode/decode, compute offload",
                usage_pct=15.0,
                optimization_potential="VA-API media pipeline, PRIME offload for iGPU tasks",
                safe_to_optimize=True,
            ))
        return resources

    def detect_vram_resources(self) -> List[Resource]:
        try:
            res = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total,power.draw,persistence_mode",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=5)
            if res.returncode != 0:
                return []
            parts = [p.strip() for p in res.stdout.split(",")]
            gpu_util, mem_used, mem_total = float(parts[0]), float(parts[1]), float(parts[2])
            draw = parts[3]
            persist = parts[4] if len(parts) > 4 else "n/a"
            pct = (mem_used / mem_total) * 100 if mem_total > 0 else 0
            free_pct = 100 - pct
            resources = [Resource(
                name="NVIDIA VRAM",
                type="vram",
                total=f"{mem_total:.0f} MB",
                used=f"{mem_used:.0f} MB, {gpu_util:.0f}% util, {draw}W",
                free=f"{mem_total - mem_used:.0f} MB free ({free_pct:.0f}% free)",
                usage_pct=pct,
                optimization_potential="GTT/system-memory pressure relief, power limit, cache prune",
                safe_to_optimize=True,
                detail={"persistence_mode": persist},
            )]
            for fmt in ("Driver Version", "FB Memory Usage"):
                pass
            return resources
        except Exception:
            return []

    def detect_cpu_resources(self) -> List[Resource]:
        resources = []
        try:
            cpuinfo = Path("/proc/cpuinfo").read_text()
            cores = cpuinfo.count("processor\t:")
            load = Path("/proc/loadavg").read_text().split()[1]
            load_pct = (float(load) / cores) * 100 if cores else 0
            resources.append(Resource(
                name="CPU Cores",
                type="cpu",
                total=f"{cores} cores",
                used=f"Load avg {load} ({load_pct:.1f}%)",
                free=f"{max(0, cores - int(float(load)))} cores idle",
                usage_pct=load_pct,
                optimization_potential="intel_pstate / frequency governor tuning",
                safe_to_optimize=True,
            ))
        except Exception:
            pass
        return resources

    def detect_memory_resources(self) -> List[Resource]:
        resources = []
        try:
            info = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                parts = line.split()
                if len(parts) >= 2:
                    info[parts[0].rstrip(":")] = int(parts[1]) * 1024
            total = info.get("MemTotal", 0)
            available = info.get("MemAvailable", 0)
            used = total - available
            pct = (used / total) * 100 if total > 0 else 0
            swap_total = info.get("SwapTotal", 0)
            swap_free = info.get("SwapFree", 0)
            resources.append(Resource(
                name="System RAM",
                type="memory",
                total=f"{total / 1024 ** 3:.1f} GB",
                used=f"{used / 1024 ** 3:.1f} GB",
                free=f"{available / 1024 ** 3:.1f} GB available",
                usage_pct=pct,
                optimization_potential="ZRAM sizing, swappiness/page-cluster, tmpfs tuning",
                safe_to_optimize=True,
                detail={"swap_total": swap_total, "swap_free": swap_free,
                        "swap_used_pct": (swap_total - swap_free) / swap_total * 100 if swap_total else 0},
            ))
        except Exception:
            pass
        return resources

    def detect_zram_resources(self) -> List[Resource]:
        resources = []
        for dev in parse_zramctl():
            try:
                disksize = int(clamp_text_size(dev["disksize"]))
                mem_used = zram_mem_used(dev["name"])
                pct = (mem_used / disksize * 100) if mem_used else 0
                free = human(disksize - mem_used) if mem_used else dev["disksize"]
                resources.append(Resource(
                    name=f"{dev['name']} (ZRAM)",
                    type="zram",
                    total=dev["disksize"],
                    used=f"{dev['data']} stored ({dev['compressed']} compressed)"
                         + (f", {human(mem_used)} RAM" if mem_used else ""),
                    free=free,
                    usage_pct=min(100.0, pct),
                    optimization_potential="keep zstd, confirm serviceable headroom",
                    safe_to_optimize=True,
                    detail={"algorithm": dev["algorithm"]},
                ))
            except Exception:
                pass
        return resources

    def detect_disk_resources(self) -> List[Resource]:
        resources = []
        try:
            res = subprocess.run(["df", "-h", "/home", "/tmp", "/var"],
                                 capture_output=True, text=True, timeout=5)
            if res.returncode == 0:
                seen = set()
                for line in res.stdout.strip().split("\n")[1:]:
                    parts = line.split()
                    if len(parts) < 6:
                        continue
                    mount = parts[5]
                    if mount in seen:
                        continue
                    seen.add(mount)
                    resources.append(Resource(
                        name=f"Disk {mount}",
                        type="disk",
                        total=parts[1],
                        used=parts[2],
                        free=parts[3],
                        usage_pct=float(parts[4].rstrip("%")),
                        optimization_potential="I/O scheduler, mount options",
                        safe_to_optimize=parts[4].rstrip("%") < "90",
                    ))
        except Exception:
            pass
        return resources

    def scan(self) -> List[Resource]:
        self.resources = []
        self.resources.extend(self.detect_gpu_resources())
        self.resources.extend(self.detect_vram_resources())
        self.resources.extend(self.detect_cpu_resources())
        self.resources.extend(self.detect_memory_resources())
        self.resources.extend(self.detect_zram_resources())
        self.resources.extend(self.detect_disk_resources())
        return self.resources

    def sysctl_value(self, key: str) -> str | None:
        try:
            res = subprocess.run(["sysctl", "-n", key], capture_output=True, text=True, timeout=5)
            return res.stdout.strip() if res.returncode == 0 else None
        except Exception:
            return None

    def suggest_optimizations(self) -> List[Optimization]:
        opts: List[Optimization] = []
        swappiness = self.sysctl_value("vm.swappiness")
        page_cluster = self.sysctl_value("vm.page-cluster")

        if swappiness and not (100 <= int(swappiness) <= 180):
            opts.append(Optimization(
                resource="System RAM",
                action="vm.swappiness -> 100 (zram-optimal certainty band)",
                expected_gain="Use compressed swap before eager drop of clean pages",
                reversible=True,
                command="write /etc/sysctl.d/70-resource-optimizer.conf",
            ))

        if page_cluster and page_cluster != "0":
            opts.append(Optimization(
                resource="ZRAM swap",
                action="vm.page-cluster -> 0 (no multi-page swap readahead)",
                expected_gain="Lower zram latency, less wasted compress cycles",
                reversible=True,
                command="write /etc/sysctl.d/70-resource-optimizer.conf",
            ))

        for res in self.resources:
            if res.type == "zram" and "zstd" not in str(res.detail.get("algorithm", "")):
                opts.append(Optimization(
                    resource=res.name,
                    action="comp_algorithm -> zstd",
                    expected_gain="Best compression ratio for mixed workloads",
                    reversible=True,
                    command=f"echo zstd > /sys/block/zram0/comp_algorithm" if "zram0" in res.name else "",
                ))
            if res.type == "vram" and res.usage_pct > 90:
                opts.append(Optimization(
                    resource=res.name,
                    action="VRAM at {:.0f}%: prune DXVK shader caches + verify offload".format(res.usage_pct),
                    expected_gain="Free VRAM headroom for games",
                    reversible=False,
                    command="sysalloc vram --prune",
                ))
            if res.type == "memory" and res.usage_pct > 80 and res.detail and res.detail["swap_used_pct"] > 70:
                opts.append(Optimization(
                    resource="System RAM",
                    action="Swap pressure ({}% of swap used): confirm zram priority is primary".format(
                        round(res.detail["swap_used_pct"], 1)),
                    expected_gain="Keep disk swapfile as last-resort only",
                    reversible=True,
                    command="write /etc/sysctl.d/70-resource-optimizer.conf",
                ))

        self.optimizations = opts
        return opts

    def generate_global_strategy(self) -> Dict:
        return {
            "philosophy": "Use idle hardware resources before adding new hardware",
            "priorities": [
                "1. ZRAM at top priority for burst pressure, swapfile as slow fallback",
                "2. iGPU for media/compute so the dGPU VRAM stays free for games",
                "3. tmpfs for /tmp so ephemeral writes stay in RAM (zram-backed)",
                "4. Reversible sysctl/profile: only what the current state shows is off",
            ],
            "auto_apply": [
                "vm.swappiness in zram-optimal 100-180 band (detected, idempotent)",
                "vm.page-cluster=0 (detected)",
                "zram with zstd + primary priority 100 (detected)",
                "tmpfs /tmp sized to a fraction of RAM (detected)",
            ],
            "monitoring": [
                "RAM available < 512 MB -> warn",
                "zram > 90% of disksize -> warn",
                "VRAM > 90% used -> prune suggestion",
                "New NVRM/NV_ERR_NO_MEMORY kernel events -> warn (RAM-pressure signal)",
            ],
        }

    def generate_uhd_strategy(self) -> Dict:
        return {
            "primary_use": "Power-efficient media pipeline so the dGPU stays idle",
            "stack": [
                "intel-media-driver (VA-API)",
                "PRIME: iGPU primary, dGPU only for heavy 3D via prime-run/offload",
                "i915 RC6 power saving",
            ],
            "estimated_power_savings": "5-15W under typical loads",
        }


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="System resource optimizer - scan")
    parser.add_argument("--apply", action="store_true", help="Apply optimizations (see auto_optimizer.py)")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--uhd-strategy", action="store_true", help="Show UHD-specific strategy")
    parser.add_argument("--global-strategy", action="store_true", help="Show global strategy")
    args = parser.parse_args()

    optimizer = SystemOptimizer(dry_run=not args.apply)
    resources = optimizer.scan()
    optimizations = optimizer.suggest_optimizations()

    if args.uhd_strategy:
        print(json.dumps(optimizer.generate_uhd_strategy(), indent=2))
        return 0
    if args.global_strategy:
        print(json.dumps(optimizer.generate_global_strategy(), indent=2))
        return 0
    if args.json:
        print(json.dumps({
            "resources": [asdict(r) for r in resources],
            "optimizations": [asdict(o) for o in optimizations],
        }, indent=2))
        return 0

    print("=" * 70)
    print("SYSTEM RESOURCE / ALLOCATION SCAN")
    print("=" * 70)
    for res in resources:
        print(f"\n{res.name} [{res.type.upper()}]  {res.usage_pct:.1f}% used")
        print(f"  Total: {res.total}")
        print(f"  Used:  {res.used}")
        print(f"  Free:  {res.free}")
        print(f"  Potential: {res.optimization_potential}")
        print(f"  Safe to optimize: {'YES' if res.safe_to_optimize else 'NO'}")

    print("\n" + "=" * 70)
    print("SUGGESTED OPTIMIZATIONS")
    print("=" * 70)
    for i, opt in enumerate(optimizations, 1):
        print(f"\n{i}. {opt.resource}")
        print(f"   Action:   {opt.action}")
        print(f"   Expected: {opt.expected_gain}")
        print(f"   Reversible: {'YES' if opt.reversible else 'NO'}")

    print("\n" + "=" * 70)
    print("No system changes made. Apply with:  sudo sysalloc apply")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())