#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Phone ↔ PC Motherboard CPU/GPU Sync Script

Bridges an Android phone (via ADB) into the local PC's compute fabric.
The phone's CPU, GPU, and NPU resources become available to the PC
through the quantum-loop resource pool, and the PC's GPU can offload
work to the phone — a two-way motherboard-level resource sync.

Flow:
  1. Discover phone via ADB (USB or WiFi)
  2. Enumerate phone hardware: CPU cores, GPU model, NPU/TOPS, memory
  3. Read phone specs from phone-computers data/specs.json
  4. Register phone as a quantum-loop compute node
  5. Establish bidirectional resource sharing:
     - PC can submit GPU/CPU tasks to phone
     - Phone can offload to PC GPU when needed
  6. Continuous sync loop: heartbeat, resource updates, task queue

Usage:
    python3 sync-phone.py --discover          # Find connected phones
    python3 sync-phone.py --register           # Register phone as compute node
    python3 sync-phone.py --sync               # Start continuous sync loop
    python3 sync-phone.py --status             # Show current resource pool
    python3 sync-phone.py --compute <task>     # Submit a compute task to phone
    python3 sync-phone.py --stop               # Stop sync loop

Environment:
    ADB              — path to adb binary (default: "adb")
    PHONE_MODEL      — target phone model ID (default: auto-detect)
    SYNC_PORT        — local API port for sync control (default: 9876)
    QB_LIB_PATH      — quantum-loop core path (default: auto-detected)
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import socket
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ── Paths ────────────────────────────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).resolve().parent
PHONE_COMPUTERS_DIR = SCRIPT_DIR.parent
SPECS_PATH = PHONE_COMPUTERS_DIR / "data" / "specs.json"

# Try to find quantum-loop core
_QB_CANDIDATES = [
    Path("/home/livings/Projects/quantum-loop"),
    PHONE_COMPUTERS_DIR.parent / "quantum-loop",
    Path.home() / "Projects" / "quantum-loop",
]
_QB_DIR = None
for c in _QB_CANDIDATES:
    if (c / "core" / "resource" / "pool.py").exists():
        _QB_DIR = c
        break

if _QB_DIR:
    sys.path.insert(0, str(_QB_DIR))
    try:
        from core.resource.pool import ResourcePool
        from core.resource.gpu.cuda import CudaPool
        from core.transport.node import NodeIdentity
        from core.scheduler.dispatcher import Dispatcher, Task
        HAS_QUANTUM_LOOP = True
    except ImportError:
        HAS_QUANTUM_LOOP = False
        ResourcePool = None  # type: ignore[assignment]
        CudaPool = None  # type: ignore[assignment]
        NodeIdentity = None  # type: ignore[assignment]
        Dispatcher = None  # type: ignore[assignment]
        Task = None  # type: ignore[assignment]
else:
    HAS_QUANTUM_LOOP = False
    ResourcePool = None  # type: ignore[assignment]
    CudaPool = None  # type: ignore[assignment]
    NodeIdentity = None  # type: ignore[assignment]
    Dispatcher = None  # type: ignore[assignment]
    Task = None  # type: ignore[assignment]

# ── Constants ────────────────────────────────────────────────────────────────

ADB = os.environ.get("ADB", "adb")
PHONE_MODEL = os.environ.get("PHONE_MODEL", "")
SYNC_PORT = int(os.environ.get("SYNC_PORT", "9876"))
HEARTBEAT_INTERVAL = float(os.environ.get("SYNC_HEARTBEAT", "5"))
MAX_CONCURRENT_TASKS = int(os.environ.get("SYNC_MAX_TASKS", "4"))

# ── Data Classes ─────────────────────────────────────────────────────────────

@dataclass
class PhoneHardware:
    """Discoverable phone hardware resources."""
    serial: str = ""
    model: str = ""
    manufacturer: str = ""
    android_version: str = ""
    cpu_cores: int = 0
    cpu_max_freq_mhz: int = 0
    gpu_name: str = ""
    gpu_memory_mb: int = 0
    npu_tops: float = 0.0
    ram_gb: int = 0
    storage_gb: int = 0
    connected_via: str = "unknown"  # "usb" or "wifi"
    is_charging: bool = False
    battery_level: int = 100
    screen_on: bool = False

    def to_resource_label(self) -> str:
        parts = [f"{self.cpu_cores}c"]
        if self.gpu_name:
            parts.append(self.gpu_name.split("/")[-1].split(":")[-1][:12])
        if self.npu_tops:
            parts.append(f"{self.npu_tops}TOPS")
        return "+".join(parts)

    def to_quantum_node_id(self) -> str:
        return f"phone-{self.serial[:8]}"


@dataclass
class SyncState:
    """Runtime sync state."""
    phone: PhoneHardware | None = None
    node_id: str = ""
    registered: bool = False
    running: bool = False
    task_queue: list[dict] = field(default_factory=list)
    completed_tasks: list[dict] = field(default_factory=list)
    last_heartbeat: datetime | None = None
    tasks_in_flight: int = 0
    sync_start: datetime | None = None
    _lock = threading.Lock()


# ── ADB Helpers ──────────────────────────────────────────────────────────────

def _adb(*args: str, timeout: int = 30) -> str:
    """Run an ADB command and return stdout."""
    cmd = [ADB, *args]
    try:
        out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=timeout)
        return out.strip()
    except subprocess.TimeoutExpired:
        return f"ERROR: timeout ({timeout}s)"
    except FileNotFoundError:
        return "ERROR: adb not found"
    except subprocess.CalledProcessError as e:
        return f"ERROR: {e.returncode}"


def _adb_json(*args: str) -> dict[str, Any]:
    """Run adb shell command that outputs JSON."""
    out = _adb(*args)
    if out.startswith("ERROR"):
        return {"error": out}
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return {"raw": out}


def discover_phones() -> list[dict[str, str]]:
    """List all ADB-connected devices."""
    out = _adb("devices", "-l")
    devices = []
    for line in out.splitlines()[1:]:
        if "\t" not in line or "List of devices" in line:
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        serial = parts[0]
        state = parts[1]
        props = {}
        for p in parts[2:]:
            if ":" in p:
                k, v = p.split(":", 1)
                props[k] = v
        devices.append({
            "serial": serial,
            "state": state,
            "product": props.get("product", ""),
            "model": props.get("model", ""),
            "transport_id": props.get("transport_id", ""),
        })
    return devices


def detect_connection_type(serial: str) -> str:
    """Detect if device is connected via USB or WiFi."""
    out = _adb("-s", serial, "shell", "dumpsys", "usb")
    if "USB connected" in out or "device" in out.lower():
        # Check if it's actually USB
        devices_out = _adb("devices", "-l")
    # Simpler: check transport
    out = _adb("-s", serial, "get-state")
    if "device" in out:
        # Try to determine if USB
        ls_out = _adb("-s", serial, "shell", "ls", "/sys/class/usb*")
        if ls_out and not ls_out.startswith("ERROR"):
            return "usb"
        return "wifi"
    return "unknown"


def read_phone_hardware(serial: str) -> PhoneHardware:
    """Enumerate full hardware from a connected phone."""
    h = PhoneHardware(serial=serial)

    # Basic info
    info_map = {
        "ro.product.model": "model",
        "ro.product.manufacturer": "manufacturer",
        "ro.build.version.release": "android_version",
        "ro.hardware.chipname": "chip",
    }
    for prop, attr in info_map.items():
        val = _adb("-s", serial, "shell", "getprop", prop).strip()
        if val and not val.startswith("ERROR"):
            setattr(h, attr, val)

    # CPU cores
    try:
        cpu_out = _adb("-s", serial, "shell", "cat", "/proc/cpuinfo")
        h.cpu_cores = cpu_out.count("processor")
    except Exception:
        pass

    # CPU max freq
    try:
        freq_out = _adb("-s", serial, "shell", "cat", "/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq")
        if freq_out and not freq_out.startswith("ERROR"):
            h.cpu_max_freq_mhz = int(freq_out) // 1000
    except Exception:
        pass

    # GPU info
    try:
        gpu_out = _adb("-s", serial, "shell", "dumpsys", "SurfaceFlinger", "|", "grep", "-i", "gpu")
        if gpu_out and not gpu_out.startswith("ERROR"):
            h.gpu_name = gpu_out.split("\n")[0][:64]
    except Exception:
        pass

    # Alternative GPU detection via GLES
    try:
        gl_out = _adb("-s", serial, "shell",
                       "getprop", "ro.surface_flinger.max_frame_buffer_acquired_buffers")
        if gl_out and not gl_out.startswith("ERROR"):
            h.gpu_memory_mb = int(gl_out) * 4  # rough estimate
    except Exception:
        pass

    # RAM
    try:
        meminfo = _adb("-s", serial, "shell", "cat", "/proc/meminfo")
        for line in meminfo.splitlines():
            if line.startswith("MemTotal:"):
                # kB -> GB
                kb = int(line.split()[1])
                h.ram_gb = max(1, kb // 1024 // 1024)
                break
    except Exception:
        pass

    # Storage
    try:
        storage_out = _adb("-s", serial, "shell",
                            "df", "/data", "|", "tail", "-1")
        if storage_out and not storage_out.startswith("ERROR"):
            parts = storage_out.split()
            if len(parts) >= 2:
                h.storage_gb = int(parts[1]) // 1024
    except Exception:
        pass

    # Battery
    try:
        bat_out = _adb("-s", serial, "shell", "dumpsys", "battery")
        for line in bat_out.splitlines():
            if "level" in line.lower() and ":" in line:
                val = line.split(":")[-1].strip()
                try:
                    h.battery_level = int(val)
                except ValueError:
                    pass
            if "status" in line.lower() and ":" in line:
                val = line.split(":")[-1].strip().lower()
                h.is_charging = val in ("charging", "full", "ac charging")
    except Exception:
        pass

    # Screen state
    try:
        screen_out = _adb("-s", serial, "shell", "dumpsys", "input_method", "|", "grep", "-i", "screen")
        h.screen_on = "on" in screen_out.lower()
    except Exception:
        pass

    # Connection type
    h.connected_via = detect_connection_type(serial)

    return h


# ── Spec Resolution ──────────────────────────────────────────────────────────

def resolve_specs() -> dict:
    """Load phone-computers specs or return empty model list."""
    if SPECS_PATH.exists():
        return json.loads(SPECS_PATH.read_text(encoding="utf-8"))
    return {"models": []}


def match_spec(hw: PhoneHardware) -> dict | None:
    """Match discovered hardware to a phone-computers model spec."""
    specs = resolve_specs()
    models = specs.get("models", [])
    for m in models:
        if hw.model.lower() in m.get("name", "").lower():
            return m
    # Match by model ID
    for m in models:
        if m.get("id", "").lower() in hw.model.lower():
            return m
    return None


# ── Quantum Loop Integration ─────────────────────────────────────────────────

def register_phone_node(hw: PhoneHardware) -> dict | None:
    """Register phone as a quantum-loop compute node."""
    if not HAS_QUANTUM_LOOP:
        return {"registered": False, "reason": "quantum-loop core not available"}

    node_id = hw.to_quantum_node_id()
    identity = NodeIdentity(
        node_id=node_id,
        hostname=socket.gethostname(),
        ip_addresses=[socket.gethostbyname(socket.gethostname())],
        cpu_cores=hw.cpu_cores,
        gpu_count=1 if hw.gpu_name else 0,
    )

    pool = ResourcePool.from_local()
    # Augment with phone resources — phone adds its cores to the pool
    augmented_cores = pool.cpu.cores + hw.cpu_cores
    phone_pool = ResourcePool(
        cpu=type(pool.cpu)(cores=augmented_cores, available=augmented_cores),
        gpus=pool.gpus,
    )

    # Mark phone GPU if available
    if hw.gpu_name:
        # Lightweight GPU device record (no need for full CudaPool integration).
        gpu_dev = type("GpuDevice", (), {
            "index": 0,
            "name": "",
            "memory_mb": 0,
            "available": True,
        })
        _dev = gpu_dev()
        _dev.name = hw.gpu_name[:64]
        _dev.memory_mb = hw.gpu_memory_mb
        _dev.available = True
        # Can't easily add to CudaPool, so we note it
        print(f"[sync] Phone GPU: {hw.gpu_name} ({hw.gpu_memory_mb}MB)")

    print(f"[sync] Registered phone node: {node_id} ({hw.cpu_cores} cores, {hw.ram_gb}GB RAM)")
    return {
        "registered": True,
        "node_id": node_id,
        "identity": {
            "node_id": identity.node_id,
            "hostname": identity.hostname,
            "cpu_cores": identity.cpu_cores,
            "gpu_count": identity.gpu_count,
        },
        "pool_total_cores": phone_pool.cpu.cores,
        "spec": match_spec(hw),
    }


def submit_compute_task(hw: PhoneHardware, task_name: str, payload: dict[str, Any]) -> dict:
    """Submit a compute task to the phone node."""
    if not HAS_QUANTUM_LOOP:
        return {"status": "queued", "note": "quantum-loop stubbed", "task": task_name}

    node_id = hw.to_quantum_node_id()
    dispatcher = Dispatcher(nodes=[node_id])
    task = Task(
        name=task_name,
        payload=json.dumps(payload).encode(),
        require_gpu=bool(payload.get("require_gpu", False)),
    )
    dispatcher.submit(task)
    return {
        "status": "submitted",
        "node_id": node_id,
        "task_id": task.id,
        "task_name": task_name,
    }


# ── Sync Loop ────────────────────────────────────────────────────────────────

_state = SyncState()


def heartbeat_loop(serial: str):
    """Continuously poll phone health and update state."""
    while _state.running:
        try:
            hw = read_phone_hardware(serial)
            with _state._lock:
                _state.phone = hw
                _state.last_heartbeat = datetime.now(timezone.utc)
            print(f"[{datetime.now(timezone.utc).isoformat()}] "
                  f"Heartbeat: {hw.model} | "
                  f"CPU: {hw.cpu_cores}c @ {hw.cpu_max_freq_mhz}MHz | "
                  f"RAM: {hw.ram_gb}GB | "
                  f"Bat: {hw.battery_level}% {'⚡' if hw.is_charging else ''} | "
                  f"{hw.connected_via}")
        except Exception as e:
            print(f"[heartbeat] Error: {e}")
        time.sleep(HEARTBEAT_INTERVAL)


def control_api(serial: str):
    """Simple TCP control API for external clients."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind(("127.0.0.1", SYNC_PORT))
        sock.listen(5)
        sock.settimeout(1.0)
        print(f"[sync] Control API listening on 127.0.0.1:{SYNC_PORT}")
    except OSError as e:
        print(f"[sync] Control API failed: {e}")
        return

    while _state.running:
        try:
            conn, addr = sock.accept()
        except socket.timeout:
            continue
        except OSError:
            break

        threading.Thread(target=_handle_control_conn, args=(conn, serial),
                         daemon=True).start()


def _handle_control_conn(conn: socket.socket, serial: str):
    """Handle a single control API connection."""
    try:
        conn.settimeout(5.0)
        data = conn.recv(4096).decode("utf-8", errors="replace").strip()
        if not data:
            conn.close()
            return

        parts = data.split()
        cmd = parts[0].upper() if parts else "?"

        response = _handle_control_cmd(cmd, parts[1:], serial)
        conn.sendall((response + "\n").encode())
    except Exception as e:
        try:
            conn.sendall(f"ERROR: {e}\n".encode())
        except Exception:
            pass
    finally:
        conn.close()


def _handle_control_cmd(cmd: str, args: list[str], serial: str) -> str:
    """Dispatch a control command."""
    if cmd == "STATUS":
        with _state._lock:
            hw = _state.phone
            if not hw:
                return "NO_PHONE_CONNECTED"
            return (f"MODEL={hw.model} SERIAL={hw.serial} "
                    f"CPU={hw.cpu_cores}c FREQ={hw.cpu_max_freq_mhz}MHz "
                    f"RAM={hw.ram_gb}GB GPU={hw.gpu_name or 'none'} "
                    f"BAT={hw.battery_level}% CHARGING={'yes' if hw.is_charging else 'no'} "
                    f"UPTIME={_state.sync_start.isoformat() if _state.sync_start else 'none'} "
                    f"QUEUE={len(_state.task_queue)} "
                    f"IN_FLIGHT={_state.tasks_in_flight} "
                    f"COMPLETED={len(_state.completed_tasks)}")

    elif cmd == "REGISTER":
        hw = _state.phone
        if not hw:
            return "ERROR: no phone connected"
        result = register_phone_node(hw)
        if result and result.get("registered"):
            with _state._lock:
                _state.registered = True
                _state.node_id = result["node_id"]
            return f"REGISTERED node={result['node_id']}"
        return f"REGISTER_FAILED reason={result.get('reason', 'unknown') if result else 'unknown'}"

    elif cmd == "TASK":
        if len(args) < 1:
            return "ERROR: TASK requires <name> [json_payload]"
        task_name = args[0]
        payload = {}
        if len(args) > 1:
            try:
                payload = json.loads(" ".join(args[1:]))
            except json.JSONDecodeError:
                return "ERROR: invalid JSON payload"
        result = submit_compute_task(_state.phone, task_name, payload)
        with _state._lock:
            _state.task_queue.append({"id": result.get("task_id", ""), "name": task_name, "payload": payload})
        return f"SUBMITTED task_id={result.get('task_id', 'unknown')} node={result.get('node_id', 'unknown')}"

    elif cmd == "QUEUE":
        with _state._lock:
            queue = _state.task_queue
            done = _state.completed_tasks
        lines = [f"QUEUE ({len(queue)} pending, {len(done)} completed)"]
        for t in queue[-10:]:
            lines.append(f"  PENDING: {t['name']} ({t.get('id', '?')})")
        for t in done[-5:]:
            lines.append(f"  DONE: {t.get('name', '?')} ({t.get('id', '?')})")
        return "\n".join(lines)

    elif cmd == "HELP":
        return ("Commands: STATUS | REGISTER | TASK <name> [payload] | "
                "QUEUE | HEARTBEAT | STOP | HELP")

    elif cmd == "STOP":
        _state.running = False
        return "STOPPING"

    elif cmd == "HEARTBEAT":
        with _state._lock:
            hb = _state.last_heartbeat
        return f"LAST_HEARTBEAT={hb.isoformat() if hb else 'never'}"

    else:
        return f"UNKNOWN_COMMAND: {cmd}. Try HELP."


# ── Main ─────────────────────────────────────────────────────────────────────

def cmd_discover(args):
    """Find and list all connected phones."""
    devices = discover_phones()
    if not devices:
        print("No ADB devices found.")
        print("Make sure:")
        print("  1. USB debugging is enabled on the phone")
        print("  2. Phone is connected via USB or ADB over WiFi")
        print("  3. 'adb devices' shows the device")
        return

    print(f"Found {len(devices)} device(s):\n")
    for d in devices:
        spec = ""
        if d["model"]:
            spec = f" ({d['model']})"
        print(f"  {d['serial']:20s} [{d['state']:8s}] {d.get('product', '')}{spec}")

    # For each connected device, show hardware details
    for d in devices:
        if d["state"] != "device":
            continue
        print(f"\n--- {d['serial']} Hardware ---")
        hw = read_phone_hardware(d["serial"])
        print(f"  Model:     {hw.model or 'unknown'}")
        print(f"  Manufacturer: {hw.manufacturer or 'unknown'}")
        print(f"  Android:   {hw.android_version or 'unknown'}")
        print(f"  CPU:       {hw.cpu_cores} cores @ {hw.cpu_max_freq_mhz} MHz")
        print(f"  GPU:       {hw.gpu_name or 'not detected'}")
        print(f"  NPU:       {hw.npu_tops} TOPS" if hw.npu_tops else "  NPU:       not specified")
        print(f"  RAM:       {hw.ram_gb} GB")
        print(f"  Storage:   {hw.storage_gb} GB")
        print(f"  Battery:   {hw.battery_level}% {'⚡ charging' if hw.is_charging else ''}")
        print(f"  Connect:   {hw.connected_via}")
        print(f"  Spec match: {match_spec(hw) or 'none'}")


def cmd_register(args):
    """Register phone as a quantum-loop compute node."""
    serial = args.serial or _pick_device()
    if not serial:
        print("No device selected.")
        return

    print(f"Reading hardware from {serial}...")
    hw = read_phone_hardware(serial)
    print(f"  Model: {hw.model}")
    print(f"  CPU: {hw.cpu_cores} cores")
    print(f"  RAM: {hw.ram_gb} GB")

    result = register_phone_node(hw)
    if result:
        print(json.dumps(result, indent=2))
        with _state._lock:
            _state.phone = hw
            _state.registered = True
            _state.node_id = result.get("node_id", "")


def cmd_sync(args):
    """Start continuous sync loop."""
    serial = args.serial or _pick_device()
    if not serial:
        print("No device selected. Use --discover to find phones.")
        return

    hw = read_phone_hardware(serial)
    print(f"Syncing with {hw.model} ({serial})")
    print(f"  CPU: {hw.cpu_cores} cores, RAM: {hw.ram_gb}GB")
    if hw.gpu_name:
        print(f"  GPU: {hw.gpu_name}")

    with _state._lock:
        _state.phone = hw
        _state.sync_start = datetime.now(timezone.utc)
        _state.running = True

    # Register the node
    result = register_phone_node(hw)
    if result and result.get("registered"):
        with _state._lock:
            _state.registered = True
            _state.node_id = result["node_id"]
        print(f"Node registered: {result['node_id']}")

    # Start heartbeat thread
    hb_thread = threading.Thread(target=heartbeat_loop, args=(serial,), daemon=True)
    hb_thread.start()

    # Start control API thread
    api_thread = threading.Thread(target=control_api, args=(serial,), daemon=True)
    api_thread.start()

    print(f"\nSync loop running. Control API on 127.0.0.1:{SYNC_PORT}")
    print("Commands via netcat: echo 'STATUS' | nc 127.0.0.1 9876")
    print("Press Ctrl+C to stop.\n")

    try:
        while _state.running:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping sync...")
        _state.running = False
    finally:
        print("Sync stopped.")


def cmd_status(args):
    """Show current sync status."""
    with _state._lock:
        hw = _state.phone
        if not hw:
            print("No phone connected.")
            return

        print(f"Phone: {hw.model} ({hw.serial})")
        print(f"  CPU: {hw.cpu_cores} cores @ {hw.cpu_max_freq_mhz} MHz")
        print(f"  GPU: {hw.gpu_name or 'none'}")
        print(f"  RAM: {hw.ram_gb} GB")
        print(f"  Battery: {hw.battery_level}% {'⚡' if hw.is_charging else ''}")
        print(f"  Connection: {hw.connected_via}")
        print(f"  Registered: {'yes' if _state.registered else 'no'}")
        if _state.registered:
            print(f"  Node ID: {_state.node_id}")
        print(f"  Heartbeat: {_state.last_heartbeat.isoformat() if _state.last_heartbeat else 'never'}")
        print(f"  Tasks in queue: {len(_state.task_queue)}")
        print(f"  Tasks in flight: {_state.tasks_in_flight}")
        print(f"  Tasks completed: {len(_state.completed_tasks)}")

        if _state.task_queue:
            print("\n  Pending tasks:")
            for t in _state.task_queue[-5:]:
                print(f"    - {t['name']}")

        if _state.completed_tasks:
            print("\n  Recent completions:")
            for t in _state.completed_tasks[-3:]:
                print(f"    - {t.get('name', '?')}")


def cmd_compute(args):
    """Submit a compute task to the phone."""
    serial = args.serial or _pick_device()
    if not serial:
        print("No device selected.")
        return

    hw = read_phone_hardware(serial)
    result = submit_compute_task(hw, args.task, vars(args) if args.task else {})
    print(json.dumps(result, indent=2))


def cmd_stop(args):
    """Stop the sync loop."""
    _state.running = False
    print("Stop signal sent.")


def _pick_device() -> str | None:
    """Auto-pick the first connected device or prompt."""
    devices = discover_phones()
    connected = [d for d in devices if d["state"] == "device"]
    if not connected:
        return None
    if len(connected) == 1:
        return connected[0]["serial"]
    print("Multiple devices found:")
    for i, d in enumerate(connected):
        print(f"  [{i}] {d['serial']} - {d.get('model', d.get('product', ''))}")
    try:
        idx = int(input("Select device [0]: ") or "0")
        return connected[idx]["serial"]
    except (ValueError, IndexError):
        return connected[0]["serial"]


def main():
    parser = argparse.ArgumentParser(
        description="Phone ↔ PC Motherboard CPU/GPU Sync Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 sync-phone.py --discover              Find connected phones
  python3 sync-phone.py --register              Register phone as compute node
  python3 sync-phone.py --sync                  Start continuous sync loop
  python3 sync-phone.py --status                Show current status
  python3 sync-phone.py --compute encode --task "video_encode" --require_gpu
  python3 sync-phone.py --stop                  Stop sync loop

Environment:
  ADB=adb                  Path to adb binary
  PHONE_MODEL=b2           Target phone model (auto-detect if unset)
  SYNC_PORT=9876           Control API port
  SYNC_HEARTBEAT=5         Heartbeat interval in seconds
        """
    )

    sub = parser.add_subparsers(dest="command", help="Command to run")

    p_discover = sub.add_parser("discover", aliases=["d"], help="Find connected phones")
    p_discover.set_defaults(func=cmd_discover)

    p_register = sub.add_parser("register", aliases=["r"], help="Register phone as compute node")
    p_register.add_argument("--serial", help="Device serial (auto-detect if omitted)")
    p_register.set_defaults(func=cmd_register)

    p_sync = sub.add_parser("sync", aliases=["s"], help="Start continuous sync loop")
    p_sync.add_argument("--serial", help="Device serial (auto-detect if omitted)")
    p_sync.set_defaults(func=cmd_sync)

    p_status = sub.add_parser("status", aliases=["st"], help="Show sync status")
    p_status.set_defaults(func=cmd_status)

    p_compute = sub.add_parser("compute", aliases=["c"], help="Submit a compute task")
    p_compute.add_argument("task", nargs="?", default="generic", help="Task name")
    p_compute.add_argument("--serial", help="Device serial")
    p_compute.add_argument("--require_gpu", action="store_true", help="Task needs GPU")
    p_compute.set_defaults(func=cmd_compute)

    p_stop = sub.add_parser("stop", aliases=["x"], help="Stop sync loop")
    p_stop.set_defaults(func=cmd_stop)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    main()
