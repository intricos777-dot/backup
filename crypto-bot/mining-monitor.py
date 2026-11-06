#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Mining Monitor - Tracks hashrate, shares, and block notifications.

Watches the four systemd user services and sends stats to the crypto-bot API
for dashboard display. Uses only Python stdlib (no third-party deps).

Services monitored:
  mine-gpu.service   (GPU: SRBMiner-MULTI, autolykos2/BTC via NiceHash)
  mine-ltc.service   (CPU: minerd, scrypt/LTC via viabtc)
  mine-doge.service  (CPU: minerd, scrypt/DOGE via zpool)
  mine-btc.service   (CPU: minerd, sha256d/BTC via ckpool solo)
"""

import asyncio
import json
import re
import time
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

# ── Service-to-monitor mapping ──
# Keys are internal identifiers; SYSTEMD_UNITS maps them to actual unit names.
MINING_SERVICES = {
    "mine-gpu": {
        "name": "GPU Miner - SRBMiner (BTC payout)",
        "currency": "BTC",
        "wallet": "33oBrFCtn7SvqULsERymwtwmM8mXSrgcd9.rig1",
        "pool": "autolykos.auto.nicehash.com:9200",
        "block_pattern": r"Block found|New block.*height",
        "hashrate_pattern": r"(\d+\.?\d*)\s*(H/s|KH/s|MH/s|GH/s|khash/s|mh/s|gh/s)",
        "share_pattern": r"accepted|rejected|share",
    },
    "cpuminer-ltc": {
        "name": "LTC CPU Miner",
        "currency": "LTC",
        "wallet": "MQ3qudKtDzSmwg7tHUV7JZTXizLYBtzffj.rig1",
        "pool": "ltc.viabtc.io:3333",
        "block_pattern": r"Block \d+.*accepted|New block",
        "hashrate_pattern": r"(\d+\.?\d*)\s*(H/s|KH/s|MH/s|GH/s|khash/s|mh/s|gh/s)",
        "share_pattern": r"Accepted|Rejected|Share.*accepted|accepted:.*%",
    },
    "cpuminer-doge": {
        "name": "DOGE CPU Miner",
        "currency": "DOGE",
        "wallet": "Dai6AHB6D4M152PWjnHNFF8v.rig1",
        "pool": "scrypt.mine.zpool.ca:3433",
        "block_pattern": r"Block \d+.*accepted|New block",
        "hashrate_pattern": r"(\d+\.?\d*)\s*(H/s|KH/s|MH/s|GH/s|khash/s|mh/s|gh/s)",
        "share_pattern": r"Accepted|Rejected|Share.*accepted|accepted:.*%",
    },
    "cpuminer-btc": {
        "name": "BTC CPU Solo Miner",
        "currency": "BTC",
        "wallet": "33oBrFCtn7SvqULsERymwtwmM8mXSrgcd9",
        "pool": "solo.ckpool.org:3333",
        "block_pattern": r"Block \d+.*accepted|New block",
        "hashrate_pattern": r"(\d+\.?\d*)\s*(H/s|KH/s|MH/s|GH/s|khash/s|mh/s|gh/s)",
        "share_pattern": r"Accepted|Rejected|Share.*accepted",
    },
}

# Map dashboard service keys to actual systemd unit names
SYSTEMD_UNITS = {
    "mine-gpu": "mine-gpu.service",
    "cpuminer-ltc": "mine-ltc.service",
    "cpuminer-doge": "mine-doge.service",
    "cpuminer-btc": "mine-btc.service",
}

# ── Stats persistence ──
STATS_FILE = Path("/home/livings/.opencode/agent-logs/mining-stats.json")
API_URL = "http://localhost:4123/agent-message"

# Notification endpoints (add your webhook URLs here)
NOTIFICATION_WEBHOOKS = {
    "ntfy": "",
    "discord": "",
    "telegram": "",
    "pushbullet": "",
}


def post_json(url: str, data: dict) -> Optional[dict]:
    """POST JSON using only stdlib urllib."""
    try:
        payload = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def read_stats_file() -> dict:
    """Read persisted stats from disk."""
    try:
        if STATS_FILE.exists():
            with open(STATS_FILE, "r") as f:
                return json.load(f)
    except Exception:
        pass
    return {"type": "mining_stats", "miners": {}, "timestamp": datetime.now().isoformat()}


def write_stats_file(payload: dict) -> None:
    """Persist stats to disk atomically."""
    try:
        STATS_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATS_FILE.with_suffix(".json.tmp")
        with open(tmp, "w") as f:
            json.dump(payload, f, indent=2)
        tmp.rename(STATS_FILE)
    except Exception as e:
        print(f"[{datetime.now()}] Failed to save stats: {e}")


class MiningMonitor:
    def __init__(self):
        self.stats: Dict[str, Dict] = {}
        self.last_block_notification: Dict[str, float] = {}

    def init_stats(self):
        for service_key, config in MINING_SERVICES.items():
            self.stats[service_key] = {
                "name": config["name"],
                "currency": config["currency"],
                "wallet": config["wallet"],
                "pool": config["pool"],
                "hashrate": "0 H/s",
                "shares_accepted": 0,
                "shares_rejected": 0,
                "uptime_start": time.time(),
                "last_block": None,
            }

    def load_stats(self):
        """Load previously persisted stats so uptime continues across restarts."""
        data = read_stats_file()
        for key, val in data.get("miners", {}).items():
            if key in self.stats:
                self.stats[key]["shares_accepted"] = val.get("shares_accepted", 0)
                self.stats[key]["shares_rejected"] = val.get("shares_rejected", 0)
                self.stats[key]["hashrate"] = val.get("hashrate", "0 H/s")
                self.stats[key]["last_block"] = val.get("last_block")
                self.stats[key]["uptime_start"] = val.get("uptime_start", time.time())

    def get_payload(self) -> dict:
        return {
            "type": "mining_stats",
            "timestamp": datetime.now().isoformat(),
            "miners": dict(self.stats),
        }

    def save_stats(self):
        """Persist stats to disk so the dashboard/API can read them."""
        write_stats_file(self.get_payload())

    def send_stats_to_api(self):
        """Send stats to crypto-bot API for dashboard display."""
        payload = self.get_payload()
        post_json(API_URL, {
            "role": "system",
            "content": json.dumps(payload),
            "source": "mining-monitor",
        })

    async def monitor_service(self, service_key: str):
        """Poll journalctl every 30s for new log lines from a miner service."""
        config = MINING_SERVICES[service_key]
        unit_name = SYSTEMD_UNITS[service_key]
        print(f"[{datetime.now()}] Monitoring {config['name']} (unit: {unit_name})")

        shares_accepted = 0
        shares_rejected = 0
        last_hashrate = "0 H/s"

        # Track which lines we've already seen (deduplication)
        seen_lines: set = set()

        while True:
            try:
                proc = await asyncio.create_subprocess_exec(
                    "journalctl", "-u", unit_name, "--no-pager", "-n", "200", "-o", "short-iso",
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout, _ = await proc.communicate()
                lines = stdout.decode("utf-8", errors="ignore").strip().split("\n")

                for line in lines:
                    if not line.strip() or line in seen_lines:
                        continue
                    seen_lines.add(line)

                    # Extract hashrate (cpuminer: "khash/s", SRBMiner: "H/s", "KH/s" etc.)
                    hashrate_match = re.search(config["hashrate_pattern"], line, re.IGNORECASE)
                    if hashrate_match:
                        val = hashrate_match.group(1)
                        unit = hashrate_match.group(2)
                        last_hashrate = f"{val} {unit}"
                        self.stats[service_key]["hashrate"] = last_hashrate

                    # Track shares (cpuminer: "accepted: 60/61", minerd: "Accepted")
                    lower = line.lower()
                    if re.search(config["share_pattern"], lower):
                        if "accepted" in lower or "accept" in lower:
                            shares_accepted += 1
                            self.stats[service_key]["shares_accepted"] = shares_accepted
                        elif "reject" in lower:
                            shares_rejected += 1
                            self.stats[service_key]["shares_rejected"] = shares_rejected

                    # Check for block found
                    if re.search(config["block_pattern"], line, re.IGNORECASE):
                        self.check_block_found(service_key, line, config)

            except Exception as e:
                print(f"[{datetime.now()}] Error monitoring {service_key}: {e}")

            await asyncio.sleep(30)

    def check_block_found(self, service_key: str, line: str, config: Dict):
        now = time.time()
        if service_key in self.last_block_notification:
            if now - self.last_block_notification[service_key] < 3600:
                return
        self.last_block_notification[service_key] = now

        self.stats[service_key]["last_block"] = datetime.now().isoformat()

        message = (
            "\U0001f389 **BLOCK FOUND!** \U0001f389\n\n"
            f"**Miner:** {config['name']}\n"
            f"**Currency:** {config['currency']}\n"
            f"**Pool:** {config['pool']}\n"
            f"**Wallet:** `{config['wallet']}`\n"
            f"**Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"**Log:** {line[:200]}"
        )
        print(f"\n{'='*60}")
        print(message)
        print(f"{'='*60}\n")

    async def report_stats_periodically(self):
        while True:
            await asyncio.sleep(60)
            self.save_stats()
            try:
                self.send_stats_to_api()
            except Exception as e:
                print(f"[{datetime.now()}] send_stats_to_api error: {e}")

    async def start(self):
        self.init_stats()
        self.load_stats()
        print(f"[{datetime.now()}] Mining Monitor started")

        tasks = []
        for service_key in MINING_SERVICES:
            tasks.append(self.monitor_service(service_key))
        tasks.append(self.report_stats_periodically())
        await asyncio.gather(*tasks)


async def main():
    monitor = MiningMonitor()
    try:
        await monitor.start()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        monitor.save_stats()


if __name__ == "__main__":
    asyncio.run(main())
