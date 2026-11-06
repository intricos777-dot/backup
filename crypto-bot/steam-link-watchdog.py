#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Steam Link Watchdog - Monitors Steam Remote Play streaming and restarts
the streaming stack when Quest 3S disconnects to prevent "dead link" cache issues.
"""

import asyncio
import re
import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime

STEAM_LOG_DIR = Path.home() / ".local/share/Steam/logs"
STREAMING_LOG = STEAM_LOG_DIR / "streaming_log.txt"
CONSOLE_LOG = STEAM_LOG_DIR / "console-linux.txt"

DISCONNECT_PATTERNS = [
    r"Streaming session ended",
    r"Client disconnected",
    r"Connection lost",
    r"Streaming stopped",
    r"Remote play session ended",
    r"k_EStreamError.*Disconnect",
    r"CLIENT:.*Disconnect",
]

STEAM_RESTART_COOLDOWN = 30
last_restart = 0

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)

async def restart_steam_streaming():
    global last_restart
    now = time.time()
    if now - last_restart < STEAM_RESTART_COOLDOWN:
        log(f"Skipping restart (cooldown: {STEAM_RESTART_COOLDOWN}s)")
        return
    last_restart = now

    log("🔄 Restarting Steam Remote Play stack...")

    try:
        subprocess.run(["steam", "-shutdown"], capture_output=True, timeout=10)
        await asyncio.sleep(3)

        subprocess.Popen(["steam", "-silent", "-nochatui", "-noreactlogin"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        start_new_session=True)

        log("✅ Steam restarted, Remote Play should re-advertise")
    except Exception as e:
        log(f"❌ Failed to restart Steam: {e}")

async def tail_log(filepath: Path, patterns):
    """Tail a log file and yield matching lines."""
    filepath.touch(exist_ok=True)

    proc = await asyncio.create_subprocess_exec(
        "tail", "-F", "-n", "0", str(filepath),
        stdout=asyncio.subprocess.PIPE,
        stderr=subprocess.DEVNULL
    )

    compiled = [re.compile(p, re.IGNORECASE) for p in patterns]

    try:
        while True:
            line = await proc.stdout.readline()
            if not line:
                await asyncio.sleep(0.1)
                continue
            line = line.decode("utf-8", errors="ignore").strip()
            for pattern in compiled:
                if pattern.search(line):
                    yield line
                    break
    finally:
        proc.terminate()

async def monitor():
    log("🎮 Steam Link Watchdog started")
    log(f"Monitoring: {STREAMING_LOG}")

    async for line in tail_log(STREAMING_LOG, DISCONNECT_PATTERNS):
        log(f"🔌 Disconnect detected: {line[:120]}")
        await restart_steam_streaming()

async def main():
    try:
        await monitor()
    except KeyboardInterrupt:
        log("Shutting down...")

if __name__ == "__main__":
    asyncio.run(main())