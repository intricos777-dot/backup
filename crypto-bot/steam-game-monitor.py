#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Steam Game Monitor - Stops miners when game launches, restarts when game ends
"""

import asyncio
import subprocess
import sys
import time
from datetime import datetime

# Mining services to control
MINING_SERVICES = [
    "rvn-miner",
    "gpu-miner", 
    "cpuminer-ltc",
    "cpuminer-doge",
]

# Steam process names to watch for (games typically show as steam_app_<appid>)
# We'll detect any process with "steam" in parent chain that's using significant GPU/CPU
STEAM_PROCESS_PATTERNS = [
    "steam_app_",      # Steam game processes
    "steamwebhelper",  # Sometimes games spawn this
]

# Check interval in seconds
CHECK_INTERVAL = 10

# Minimum GPU/CPU usage to consider a process a "game" (percent)
MIN_GPU_USAGE = 5
MIN_CPU_USAGE = 10

class SteamGameMonitor:
    def __init__(self):
        self.miners_stopped = False
        self.game_process = None
        self.last_check = 0

    def get_steam_games(self):
        """Find running Steam game processes"""
        try:
            # Get all processes with steam in command line or parent
            result = subprocess.run(
                ["ps", "aux"],
                capture_output=True, text=True, check=True
            )
            
            games = []
            for line in result.stdout.split('\n'):
                if any(pattern in line for pattern in STEAM_PROCESS_PATTERNS):
                    # Skip the monitor itself and steam client
                    if "steam_game_monitor" in line or "steam " in line.lower() and "steam_app_" not in line:
                        continue
                    parts = line.split()
                    if len(parts) >= 11:
                        try:
                            cpu = float(parts[2])
                            mem = float(parts[3])
                            pid = parts[1]
                            cmd = ' '.join(parts[10:])
                            if cpu > MIN_CPU_USAGE or mem > MIN_GPU_USAGE:
                                games.append({"pid": pid, "cpu": cpu, "mem": mem, "cmd": cmd[:100]})
                        except (ValueError, IndexError):
                            continue
            return games
        except Exception as e:
            print(f"[{datetime.now()}] Error checking processes: {e}")
            return []

    def get_gpu_processes(self):
        """Check nvidia-smi for GPU-using processes"""
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-compute-apps=pid,process_name,used_gpu_memory", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, check=True
            )
            processes = []
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    parts = [p.strip() for p in line.split(',')]
                    if len(parts) >= 3:
                        pid, name, mem = parts[0], parts[1], int(parts[2])
                        if mem > 100:  # Using more than 100MB VRAM
                            processes.append({"pid": pid, "name": name, "vram_mb": mem})
            return processes
        except Exception:
            return []

    def is_game_running(self):
        """Detect if a game is currently running"""
        # Check for high GPU usage processes
        gpu_procs = self.get_gpu_processes()
        for proc in gpu_procs:
            # Skip known mining processes
            if any(miner in proc["name"].lower() for miner in ["srbminer", "cpuminer", "xmrig", "trex", "lolminer"]):
                continue
            # Skip system processes
            if proc["name"] in ["Xorg", "gnome-shell", "kwin_wayland", "plasmashell"]:
                continue
            if proc["vram_mb"] > 500:  # Game likely using significant VRAM
                return True, f"{proc['name']} (PID: {proc['pid']}, VRAM: {proc['vram_mb']}MB)"
        
        # Check for Steam game processes with high CPU
        steam_games = self.get_steam_games()
        for game in steam_games:
            return True, f"{game['cmd']} (PID: {game['pid']}, CPU: {game['cpu']}%)"
        
        return False, None

    def control_miners(self, action):
        """Start or stop mining services"""
        for service in MINING_SERVICES:
            try:
                subprocess.run(
                    ["systemctl", action, service],
                    capture_output=True, check=False
                )
                print(f"[{datetime.now()}] {action.capitalize()}ed {service}")
            except Exception as e:
                print(f"[{datetime.now()}] Failed to {action} {service}: {e}")
        
        self.miners_stopped = (action == "stop")

    async def monitor(self):
        print(f"[{datetime.now()}] Steam Game Monitor started")
        print(f"[{datetime.now()}] Watching for games... (checking every {CHECK_INTERVAL}s)")
        print(f"[{datetime.now()}] Controlled miners: {', '.join(MINING_SERVICES)}")
        
        while True:
            try:
                game_running, game_info = self.is_game_running()
                
                if game_running and not self.miners_stopped:
                    print(f"\n[{datetime.now()}] 🎮 GAME DETECTED: {game_info}")
                    print(f"[{datetime.now()}] ⛔ Stopping miners...")
                    self.control_miners("stop")
                    self.game_process = game_info
                    
                elif not game_running and self.miners_stopped:
                    print(f"\n[{datetime.now()}] 🎮 Game session ended (was: {self.game_process})")
                    print(f"[{datetime.now()}] ▶️ Restarting miners...")
                    self.control_miners("start")
                    self.game_process = None
                    
                elif game_running and self.miners_stopped:
                    # Game still running, miners already stopped
                    pass
                    
                # Print status every 5 minutes when idle
                if not game_running and not self.miners_stopped:
                    if time.time() - self.last_check > 300:
                        print(f"[{datetime.now()}] 💤 Idle - miners running, no games detected")
                        self.last_check = time.time()
                        
            except Exception as e:
                print(f"[{datetime.now()}] Monitor error: {e}")
            
            await asyncio.sleep(CHECK_INTERVAL)


async def main():
    monitor = SteamGameMonitor()
    try:
        await monitor.monitor()
    except KeyboardInterrupt:
        print(f"\n[{datetime.now()}] Shutting down...")
        if monitor.miners_stopped:
            print(f"[{datetime.now()}] Restoring miners before exit...")
            monitor.control_miners("start")


if __name__ == "__main__":
    asyncio.run(main())