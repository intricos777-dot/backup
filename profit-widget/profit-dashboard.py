#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Crypto Profit Dashboard - Desktop Widget
Shows RVN Kawpow (GPU), LTC Scrypt (CPU), DOGE Scrypt (CPU) miner stats,
faucet earnings, trading bot portfolio, and net profit/loss.
Fetches live data from SRBMiner API (port 21550) and Crypto Bot API (port 4123).
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk
import json
import urllib.request
import os
import sys
import threading
import time
import subprocess
from datetime import datetime
from typing import Optional, Dict, Any, List

# ── Configuration ──────────────────────────────────────────────────────────────
BOT_API_URL = "http://localhost:4123"
STATE_FILE = os.path.expanduser("~/.crypto/widget-state.json")
REFRESH_INTERVAL = 30  # seconds
CURRENCY_SYMBOL = "$"

# LTC/DOGE hashrate estimates (KH/s) for this CPU with 6 threads scrypt
LTC_RATE_KHS = 10.0
DOGE_RATE_KHS = 10.0

# BTC solo miner hashrate estimate (MH/s) - 4 CPU threads SHA256d
BTC_SOLO_RATE_MHS = 5.0

# Target daily profit for progress bars (configurable)
DAILY_TARGET_LTC = 2.00
DAILY_TARGET_DOGE = 0.50
DAILY_TARGET_BTC_SOLO = 0.001  # ~$65/day at current BTC price (lottery mining)

# ── Dark Theme CSS ─────────────────────────────────────────────────────────────
CSS = b"""
window {
    background: #0d1117;
}
#main-box {
    background: #0d1117;
    border: 1px solid #30363d;
    border-radius: 8px;
}
.section {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 6px;
    margin: 3px;
    padding: 6px;
}
.section-header {
    color: #8b949e;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1px;
}
.value {
    color: #c9d1d9;
    font-size: 18px;
    font-weight: bold;
}
.small-value {
    color: #c9d1d9;
    font-size: 14px;
    font-weight: bold;
}
.sub-label {
    color: #8b949e;
    font-size: 10px;
}
.profit {
    color: #3fb950;
}
.loss {
    color: #f85149;
}
.neutral {
    color: #d29922;
}
.offline {
    color: #484f58;
}
.status-dot {
    font-size: 20px;
}
#title-bar {
    background: #161b22;
    border-bottom: 1px solid #21262d;
    padding: 4px 10px;
}
#title-text {
    color: #c9d1d9;
    font-size: 12px;
    font-weight: bold;
}
#timestamp-label {
    color: #484f58;
    font-size: 9px;
}
progressbar {
    min-height: 8px;
}
progressbar trough {
    background: #21262d;
    border-radius: 4px;
    border: none;
    min-height: 8px;
}
progressbar progress {
    background: #3fb950;
    border-radius: 4px;
    border: none;
    min-height: 8px;
}
"""


# ── Helpers ────────────────────────────────────────────────────────────────────

def fetch_json(url: str, timeout: int = 5) -> Optional[Any]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "profit-widget/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode())
    except Exception:
        return None


def load_state() -> Dict:
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE) as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_state(state: Dict):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    try:
        with open(STATE_FILE, "w") as f:
            json.dump(state, f, indent=2)
    except Exception:
        pass


def format_hashrate(h: float) -> str:
    if h >= 1_000_000:
        return f"{h/1_000_000:.2f} GH/s"
    elif h >= 1_000:
        return f"{h/1_000:.2f} MH/s"
    elif h >= 1:
        return f"{h:.2f} KH/s"
    else:
        return f"{h*1000:.2f} H/s"


def format_usd(value: float) -> str:
    if value >= 0:
        return f"{CURRENCY_SYMBOL}{value:,.2f}"
    else:
        return f"-{CURRENCY_SYMBOL}{abs(value):,.2f}"


def pid_running(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def find_pid_by_cmd(fragment: str) -> Optional[int]:
    try:
        out = subprocess.check_output(
            ["pgrep", "-f", f"^cpuminer.*{fragment}"], timeout=5, stderr=subprocess.DEVNULL
        ).decode().strip()
        if out:
            return int(out.split("\n")[0])
    except Exception:
        pass
    return None


# ── Main Widget ─────────────────────────────────────────────────────────────────

class ProfitDashboard(Gtk.Window):
    def __init__(self):
        super().__init__(title="Crypto Profit Dashboard")
        self.set_default_size(440, 520)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_keep_above(True)
        self.set_resizable(True)
        self.set_title("Crypto Dashboard")

        # Data stores
        self.miner_data: Optional[Dict] = None
        self.bot_data: Optional[Dict] = None
        self.state: Dict = load_state()

        # BTC Solo Miner stats
        self.btc_solo_hashrate = 0.0
        self.btc_solo_shares = 0
        self.btc_solo_rejected = 0
        self.btc_solo_daily_est = 0.0

        self.ltc_active = False
        self.ltc_daily_est = 0.0

        self.doge_active = False
        self.doge_daily_est = 0.0

        self.bot_balance = 0.0
        self.bot_assets = 0
        self.faucet_total = self.state.get("faucet_total", 0.0)
        self.net_total = 0.0

        # Prices
        self.price_btc = 65000.0
        self.price_ltc = 75.0
        self.price_doge = 0.12

        # Apply CSS
        screen = Gdk.Screen.get_default()
        if screen:
            css_provider = Gtk.CssProvider()
            css_provider.load_from_data(CSS)
            context = Gtk.StyleContext()
            context.add_provider_for_screen(screen, css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        self._build_ui()
        self.connect("destroy", Gtk.main_quit)

        self.refresh_data()
        GLib.timeout_add_seconds(REFRESH_INTERVAL, self.refresh_data)

    def _make_progress_bar(self) -> Gtk.ProgressBar:
        bar = Gtk.ProgressBar()
        bar.set_halign(Gtk.Align.FILL)
        bar.set_hexpand(True)
        bar.set_size_request(-1, 8)
        bar.set_show_text(False)
        return bar

    def _build_ui(self):
        self.set_border_width(0)

        main_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        main_vbox.set_name("main-box")
        self.add(main_vbox)

        # ── Title bar ──
        title_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        title_box.set_name("title-bar")
        title_label = Gtk.Label(label="Crypto Profit Dashboard")
        title_label.set_name("title-text")
        title_label.set_halign(Gtk.Align.START)
        self.timestamp_label = Gtk.Label(label="")
        self.timestamp_label.set_name("timestamp-label")
        self.timestamp_label.set_halign(Gtk.Align.END)
        title_box.pack_start(title_label, True, True, 0)
        title_box.pack_end(self.timestamp_label, False, False, 0)
        main_vbox.pack_start(title_box, False, False, 0)

        # ── Content area ──
        content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        content.set_margin_start(6)
        content.set_margin_end(6)
        content.set_margin_top(6)
        content.set_margin_bottom(6)
        main_vbox.pack_start(content, True, True, 0)

        # ── BTC Solo Miner Section ──
        self._build_btc_solo_section(content)

        # ── LTC Miner Section ──
        self._build_miner_section(content, "LTC")

        # ── DOGE Miner Section ──
        self._build_miner_section(content, "DOGE")

        # ── Faucet Section ──
        self._build_faucet_section(content)

        # ── Bot Section ──
        self._build_bot_section(content)

        # ── Net Section ──
        self._build_net_section(content)

    def _build_miner_section(self, content: Gtk.Box, coin: str):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_name("section")
        box.get_style_context().add_class("section")

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        dot = Gtk.Label(label="\u25cf")
        dot.set_name("status-dot")
        dot.get_style_context().add_class("neutral")

        algos = {"RVN": "Kawpow (GPU)", "LTC": "Scrypt (CPU)", "DOGE": "Scrypt (CPU)"}
        title = Gtk.Label(label=f"MINER  ({algos[coin]})")
        title.get_style_context().add_class("section-header")
        title.set_halign(Gtk.Align.START)
        header.pack_start(dot, False, False, 0)
        header.pack_start(title, False, False, 0)
        box.pack_start(header, False, False, 0)

        # Stats row
        stats = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        stats.set_margin_start(4)

        # Hashrate
        hr_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        hr_label = Gtk.Label(label="--")
        hr_label.get_style_context().add_class("small-value")
        hr_sub = Gtk.Label(label="Hashrate")
        hr_sub.get_style_context().add_class("sub-label")
        hr_box.pack_start(hr_label, False, False, 0)
        hr_box.pack_start(hr_sub, False, False, 0)

        # Daily est
        est_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        est_label = Gtk.Label(label="--")
        est_label.get_style_context().add_class("small-value")
        est_sub = Gtk.Label(label="Est. Daily")
        est_sub.get_style_context().add_class("sub-label")
        est_box.pack_start(est_label, False, False, 0)
        est_box.pack_start(est_sub, False, False, 0)

        # Status
        st_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        st_label = Gtk.Label(label="--")
        st_label.get_style_context().add_class("small-value")
        st_sub = Gtk.Label(label="Status")
        st_sub.get_style_context().add_class("sub-label")
        st_box.pack_start(st_label, False, False, 0)
        st_box.pack_start(st_sub, False, False, 0)

        stats.pack_start(hr_box, True, True, 0)
        stats.pack_start(est_box, True, True, 0)
        stats.pack_start(st_box, True, True, 0)
        box.pack_start(stats, False, False, 0)

        # Profit bar
        bar = self._make_progress_bar()
        box.pack_start(bar, False, False, 0)

        content.pack_start(box, False, False, 0)

        # Store references
        attr = coin.lower()
        setattr(self, f"{attr}_dot", dot)
        setattr(self, f"{attr}_hr_label", hr_label)
        setattr(self, f"{attr}_est_label", est_label)
        setattr(self, f"{attr}_st_label", st_label)
        setattr(self, f"{attr}_bar", bar)

    def _build_btc_solo_section(self, content: Gtk.Box):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_name("section")
        box.get_style_context().add_class("section")

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        dot = Gtk.Label(label="\u25cf")
        dot.set_name("status-dot")
        dot.get_style_context().add_class("neutral")

        title = Gtk.Label(label="BTC SOLO MINER  (SHA256d GPU)")
        title.get_style_context().add_class("section-header")
        title.set_halign(Gtk.Align.START)
        header.pack_start(dot, False, False, 0)
        header.pack_start(title, False, False, 0)
        box.pack_start(header, False, False, 0)

        # Stats row
        stats = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        stats.set_margin_start(4)

        # Hashrate
        hr_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        hr_label = Gtk.Label(label="--")
        hr_label.get_style_context().add_class("small-value")
        hr_sub = Gtk.Label(label="Hashrate")
        hr_sub.get_style_context().add_class("sub-label")
        hr_box.pack_start(hr_label, False, False, 0)
        hr_box.pack_start(hr_sub, False, False, 0)

        # Daily est
        est_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        est_label = Gtk.Label(label="--")
        est_label.get_style_context().add_class("small-value")
        est_sub = Gtk.Label(label="Est. Daily")
        est_sub.get_style_context().add_class("sub-label")
        est_box.pack_start(est_label, False, False, 0)
        est_box.pack_start(est_sub, False, False, 0)

        # Status
        st_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        st_label = Gtk.Label(label="--")
        st_label.get_style_context().add_class("small-value")
        st_sub = Gtk.Label(label="Status")
        st_sub.get_style_context().add_class("sub-label")
        st_box.pack_start(st_label, False, False, 0)
        st_box.pack_start(st_sub, False, False, 0)

        stats.pack_start(hr_box, True, True, 0)
        stats.pack_start(est_box, True, True, 0)
        stats.pack_start(st_box, True, True, 0)
        box.pack_start(stats, False, False, 0)

        # Progress bar
        bar = self._make_progress_bar()
        box.pack_start(bar, False, False, 0)

        content.pack_start(box, False, False, 0)

        # Store references
        self.btc_solo_dot = dot
        self.btc_solo_hr_label = hr_label
        self.btc_solo_est_label = est_label
        self.btc_solo_st_label = st_label
        self.btc_solo_bar = bar

    def _build_faucet_section(self, content: Gtk.Box):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.set_name("section")
        box.get_style_context().add_class("section")

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        dot = Gtk.Label(label="\u25cf")
        dot.set_name("status-dot")
        dot.get_style_context().add_class("neutral")
        title = Gtk.Label(label="FAUCETS  (Freebitco / Cointiply)")
        title.get_style_context().add_class("section-header")
        title.set_halign(Gtk.Align.START)
        header.pack_start(dot, False, False, 0)
        header.pack_start(title, False, False, 0)
        box.pack_start(header, False, False, 0)

        vals = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        vals.set_margin_start(4)

        total_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.faucet_total_label = Gtk.Label(label=format_usd(self.faucet_total))
        self.faucet_total_label.get_style_context().add_class("small-value")
        self.faucet_total_label.get_style_context().add_class("profit")
        total_sub = Gtk.Label(label="Total Earned")
        total_sub.get_style_context().add_class("sub-label")
        total_box.pack_start(self.faucet_total_label, False, False, 0)
        total_box.pack_start(total_sub, False, False, 0)

        src_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.faucet_src_label = Gtk.Label(label="--")
        self.faucet_src_label.get_style_context().add_class("small-value")
        self.faucet_src_label.get_style_context().add_class("neutral")
        src_sub = Gtk.Label(label="Active Sources")
        src_sub.get_style_context().add_class("sub-label")
        src_box.pack_start(self.faucet_src_label, False, False, 0)
        src_box.pack_start(src_sub, False, False, 0)

        vals.pack_start(total_box, True, True, 0)
        vals.pack_start(src_box, True, True, 0)
        box.pack_start(vals, False, False, 0)
        content.pack_start(box, False, False, 0)

    def _build_bot_section(self, content: Gtk.Box):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.set_name("section")
        box.get_style_context().add_class("section")

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        dot = Gtk.Label(label="\u25cf")
        dot.set_name("status-dot")
        dot.get_style_context().add_class("neutral")
        title = Gtk.Label(label="TRADING BOT  (Grid Strategy)")
        title.get_style_context().add_class("section-header")
        title.set_halign(Gtk.Align.START)
        header.pack_start(dot, False, False, 0)
        header.pack_start(title, False, False, 0)
        box.pack_start(header, False, False, 0)

        vals = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        vals.set_margin_start(4)

        pf_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.bot_portfolio_label = Gtk.Label(label="--")
        self.bot_portfolio_label.get_style_context().add_class("small-value")
        pf_sub = Gtk.Label(label="Portfolio")
        pf_sub.get_style_context().add_class("sub-label")
        pf_box.pack_start(self.bot_portfolio_label, False, False, 0)
        pf_box.pack_start(pf_sub, False, False, 0)

        as_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.bot_assets_label = Gtk.Label(label="--")
        self.bot_assets_label.get_style_context().add_class("small-value")
        as_sub = Gtk.Label(label="Assets")
        as_sub.get_style_context().add_class("sub-label")
        as_box.pack_start(self.bot_assets_label, False, False, 0)
        as_box.pack_start(as_sub, False, False, 0)

        st_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.bot_status_label = Gtk.Label(label="--")
        self.bot_status_label.get_style_context().add_class("small-value")
        st_sub = Gtk.Label(label="Status")
        st_sub.get_style_context().add_class("sub-label")
        st_box.pack_start(self.bot_status_label, False, False, 0)
        st_box.pack_start(st_sub, False, False, 0)

        vals.pack_start(pf_box, True, True, 0)
        vals.pack_start(as_box, True, True, 0)
        vals.pack_start(st_box, True, True, 0)
        box.pack_start(vals, False, False, 0)
        content.pack_start(box, False, False, 0)

    def _build_net_section(self, content: Gtk.Box):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_name("section")
        box.get_style_context().add_class("section")

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        title = Gtk.Label(label="NET PROFIT / LOSS")
        title.get_style_context().add_class("section-header")
        title.set_halign(Gtk.Align.START)
        header.pack_start(title, False, False, 0)
        box.pack_start(header, False, False, 0)

        self.net_label = Gtk.Label(label=format_usd(0.0))
        self.net_label.get_style_context().add_class("value")
        self.net_label.set_margin_start(4)
        self.net_label.set_halign(Gtk.Align.START)
        sub = Gtk.Label(label="Combined total across all sources")
        sub.get_style_context().add_class("sub-label")
        sub.set_margin_start(4)
        sub.set_halign(Gtk.Align.START)
        box.pack_start(self.net_label, False, False, 0)
        box.pack_start(sub, False, False, 0)
        content.pack_start(box, False, False, 0)

    # ── Data Fetching ─────────────────────────────────────────────────────────

    def refresh_data(self) -> bool:
        threading.Thread(target=self._fetch_btc_solo, daemon=True).start()
        threading.Thread(target=self._fetch_bot, daemon=True).start()
        threading.Thread(target=self._fetch_faucet, daemon=True).start()
        threading.Thread(target=self._check_cpu_miners, daemon=True).start()
        threading.Thread(target=self._update_prices, daemon=True).start()

        now = datetime.now().strftime("%H:%M:%S")
        GLib.idle_add(lambda: self.timestamp_label.set_text(f"Updated: {now}"))
        return True

    def _fetch_btc_solo(self):
        # Check if BTC solo miner process is running
        btc_pid = find_pid_by_cmd("solo.ckpool.org")
        if btc_pid is None:
            self.btc_solo_hashrate = 0.0
            self.btc_solo_shares = 0
            self.btc_solo_rejected = 0
            self.btc_solo_daily_est = 0.0
            GLib.idle_add(self._update_btc_solo_ui)
            return

        # Try to get hashrate from journalctl logs (last few lines)
        try:
            out = subprocess.check_output(
                ["journalctl", "-u", "btc-solo-miner", "-n", "5", "--no-pager"],
                timeout=5, stderr=subprocess.DEVNULL
            ).decode()
            # Parse hashrate from log: "TTF @ 5087.20 kh/s"
            import re
            for line in out.split("\n"):
                if "TTF @" in line and "kh/s" in line.lower():
                    match = re.search(r'TTF @ ([\d.]+)\s*([kmg]?h/s)', line, re.IGNORECASE)
                    if match:
                        val = float(match.group(1))
                        unit = match.group(2).lower()
                        if 'mh' in unit:
                            val *= 1_000_000
                        elif 'kh' in unit:
                            val *= 1_000
                        elif 'gh' in unit:
                            val *= 1_000_000_000
                        self.btc_solo_hashrate = val
                        break
        except Exception:
            self.btc_solo_hashrate = 0.0

        # Estimate daily (lottery mining - extremely low probability)
        # At ~5 MH/s vs network ~600 EH/s = 1 in 120 billion chance per block
        # Daily est is essentially $0 for solo mining, but show hashrate
        self.btc_solo_daily_est = 0.0  # Lottery mining, no reliable daily income

        # Get shares from log if available
        try:
            out = subprocess.check_output(
                ["journalctl", "-u", "btc-solo-miner", "-n", "20", "--no-pager"],
                timeout=5, stderr=subprocess.DEVNULL
            ).decode()
            # Count accepted/rejected shares
            import re
            accepted = len(re.findall(r'accepted', out, re.IGNORECASE))
            rejected = len(re.findall(r'rejected', out, re.IGNORECASE))
            self.btc_solo_shares = accepted
            self.btc_solo_rejected = rejected
        except Exception:
            pass

        GLib.idle_add(self._update_btc_solo_ui)

    def _check_cpu_miners(self):
        ltc_pid = find_pid_by_cmd("ltc.viabtc.io")
        doge_pid = find_pid_by_cmd("zpool.ca:3433")

        self.ltc_active = ltc_pid is not None
        self.doge_active = doge_pid is not None

        # Estimate daily: hashrate_in_khs * price_per_coin * seconds_per_day * block_reward_factor
        # Scrypt: roughly 1 KH/s = ~0.0001 LTC/day and ~0.05 DOGE/day at current difficulty
        if self.ltc_active:
            self.ltc_daily_est = LTC_RATE_KHS * 0.0001 * self.price_ltc
        else:
            self.ltc_daily_est = 0.0

        if self.doge_active:
            self.doge_daily_est = DOGE_RATE_KHS * 0.005 * self.price_doge
        else:
            self.doge_daily_est = 0.0

        GLib.idle_add(self._update_cpu_miner_ui)

    def _update_btc_solo_ui(self):
        if self.btc_solo_hashrate == 0.0:
            self.btc_solo_dot.get_style_context().remove_class("profit")
            self.btc_solo_dot.get_style_context().add_class("offline")
            self.btc_solo_hr_label.set_text("Offline")
            self.btc_solo_hr_label.get_style_context().add_class("offline")
            self.btc_solo_est_label.set_text("--")
            self.btc_solo_st_label.set_text("--")
            self.btc_solo_bar.set_fraction(0.0)
            self._update_net()
            return

        self.btc_solo_dot.get_style_context().remove_class("offline")
        self.btc_solo_dot.get_style_context().add_class("profit")
        self.btc_solo_hr_label.get_style_context().remove_class("offline")

        # Format hashrate
        if self.btc_solo_hashrate >= 1_000_000_000:
            self.btc_solo_hr_label.set_text(f"{self.btc_solo_hashrate/1_000_000_000:.2f} GH/s")
        elif self.btc_solo_hashrate >= 1_000_000:
            self.btc_solo_hr_label.set_text(f"{self.btc_solo_hashrate/1_000_000:.2f} MH/s")
        elif self.btc_solo_hashrate >= 1_000:
            self.btc_solo_hr_label.set_text(f"{self.btc_solo_hashrate/1_000:.2f} KH/s")
        else:
            self.btc_solo_hr_label.set_text(f"{self.btc_solo_hashrate:.0f} H/s")

        # Solo mining is lottery - no reliable daily income
        self.btc_solo_est_label.set_text("Lottery")
        self.btc_solo_est_label.get_style_context().add_class("neutral")

        status = f"{self.btc_solo_shares} A"
        if self.btc_solo_rejected:
            status += f" | {self.btc_solo_rejected} R"
        status += " | solo.ckpool.org"
        self.btc_solo_st_label.set_text(status)

        # Progress bar for solo mining (just visual)
        self.btc_solo_bar.set_fraction(0.1)

        self._update_net()

    def _update_cpu_miner_ui(self):
        # LTC
        if self.ltc_active:
            self.ltc_dot.get_style_context().remove_class("offline")
            self.ltc_dot.get_style_context().add_class("profit")
            self.ltc_hr_label.get_style_context().remove_class("offline")
            self.ltc_hr_label.set_text(f"{LTC_RATE_KHS:.1f} KH/s")
            self.ltc_est_label.set_text(format_usd(self.ltc_daily_est))
            self.ltc_est_label.get_style_context().add_class("profit")
            self.ltc_st_label.set_text("ViaBTC")
            pct = min(self.ltc_daily_est / DAILY_TARGET_LTC, 1.0) if DAILY_TARGET_LTC > 0 else 0
            self.ltc_bar.set_fraction(pct)
        else:
            self.ltc_dot.get_style_context().remove_class("profit")
            self.ltc_dot.get_style_context().add_class("offline")
            self.ltc_hr_label.set_text("Offline")
            self.ltc_hr_label.get_style_context().add_class("offline")
            self.ltc_est_label.set_text("--")
            self.ltc_st_label.set_text("--")
            self.ltc_bar.set_fraction(0.0)

        # DOGE
        if self.doge_active:
            self.doge_dot.get_style_context().remove_class("offline")
            self.doge_dot.get_style_context().add_class("profit")
            self.doge_hr_label.get_style_context().remove_class("offline")
            self.doge_hr_label.set_text(f"{DOGE_RATE_KHS:.1f} KH/s")
            self.doge_est_label.set_text(format_usd(self.doge_daily_est))
            self.doge_est_label.get_style_context().add_class("profit")
            self.doge_st_label.set_text("MillPools")
            pct = min(self.doge_daily_est / DAILY_TARGET_DOGE, 1.0) if DAILY_TARGET_DOGE > 0 else 0
            self.doge_bar.set_fraction(pct)
        else:
            self.doge_dot.get_style_context().remove_class("profit")
            self.doge_dot.get_style_context().add_class("offline")
            self.doge_hr_label.set_text("Offline")
            self.doge_hr_label.get_style_context().add_class("offline")
            self.doge_est_label.set_text("--")
            self.doge_st_label.set_text("--")
            self.doge_bar.set_fraction(0.0)

        self._update_net()

    PRICE_CACHE: Dict[str, float] = {
        "BTC": 65000.0, "ETH": 3400.0, "SOL": 140.0, "AVAX": 30.0,
        "DOGE": 0.12, "LTC": 75.0, "RVN": 0.02, "USDT": 1.0,
        "USDC": 1.0, "BCH": 350.0,
    }
    PRICE_CACHE_TIME = 0

    def _update_prices(self):
        now = time.time()
        if now - self.PRICE_CACHE_TIME < 300:
            return
        coin_ids = {
            "RVN": "ravencoin", "LTC": "litecoin", "DOGE": "dogecoin",
            "BTC": "bitcoin", "ETH": "ethereum",
        }
        ids = ",".join(coin_ids.values())
        data = fetch_json(f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd", timeout=5)
        if data:
            for symbol, cid in coin_ids.items():
                if cid in data and "usd" in data[cid]:
                    self.PRICE_CACHE[symbol] = float(data[cid]["usd"])
            self.PRICE_CACHE_TIME = now

        self.price_btc = self.PRICE_CACHE.get("BTC", 65000.0)
        self.price_ltc = self.PRICE_CACHE.get("LTC", 75.0)
        self.price_doge = self.PRICE_CACHE.get("DOGE", 0.12)
        # Recalc estimates with fresh prices
        if self.ltc_active:
            self.ltc_daily_est = LTC_RATE_KHS * 0.0001 * self.price_ltc
        if self.doge_active:
            self.doge_daily_est = DOGE_RATE_KHS * 0.005 * self.price_doge

    def _fetch_bot(self):
        data = fetch_json(f"{BOT_API_URL}/status-public")
        if data is None:
            self.bot_data = None
            GLib.idle_add(self._update_bot_ui)
            return

        self.bot_data = data
        self._update_prices()

        faucet_balances = data.get("faucetBalances", {})
        faucet_total_usd = data.get("faucetTotalUsd", 0.0)

        total_usd = faucet_total_usd
        asset_count = 0
        for faucet_id, balances in faucet_balances.items():
            if isinstance(balances, list):
                for bal in balances:
                    if isinstance(bal, dict) and bal.get("balance", 0) > 0:
                        asset_count += 1

        self.bot_balance = total_usd
        self.bot_assets = asset_count
        GLib.idle_add(self._update_bot_ui)

    def _update_bot_ui(self):
        if self.bot_data is None:
            self.bot_portfolio_label.set_text("Offline")
            self.bot_portfolio_label.get_style_context().add_class("offline")
            self.bot_assets_label.set_text("--")
            self.bot_status_label.set_text("Offline")
            self._update_net()
            return

        self.bot_portfolio_label.get_style_context().remove_class("offline")
        self.bot_portfolio_label.set_text(format_usd(self.bot_balance))
        if self.bot_balance > 0:
            self.bot_portfolio_label.get_style_context().add_class("profit")
        else:
            self.bot_portfolio_label.get_style_context().add_class("neutral")

        self.bot_assets_label.set_text(str(self.bot_assets))

        status = self.bot_data.get("status", "running")
        if status in ("running", "ok"):
            self.bot_status_label.set_text("Running")
            self.bot_status_label.get_style_context().add_class("profit")

        self._update_net()

    def _fetch_faucet(self):
        api_data = fetch_json(f"{BOT_API_URL}/faucet/balances", timeout=3)
        if api_data and isinstance(api_data, dict):
            total = 0.0
            active = 0
            sources = {}
            for faucet_id, balances in api_data.items():
                if isinstance(balances, list):
                    for bal in balances:
                        if isinstance(bal, dict):
                            amt = float(bal.get("balance", 0))
                            if amt > 0:
                                # Convert BTC to USD
                                btc_price = self.PRICE_CACHE.get("BTC", 65000.0)
                                if bal.get("currency") == "BTC":
                                    usd_amt = amt * btc_price
                                else:
                                    usd_amt = amt * self.PRICE_CACHE.get(bal.get("currency", "").upper(), 1.0)
                                total += usd_amt
                                active += 1
                                sources[faucet_id] = sources.get(faucet_id, 0) + usd_amt
            self.faucet_total = max(total, self.state.get("faucet_total", 0.0))
            self.state["faucet_sources"] = sources
            self.state["faucet_total"] = self.faucet_total
            save_state(self.state)
            GLib.idle_add(lambda: self._update_faucet_ui(active))
            return

        self.faucet_total = self.state.get("faucet_total", 0.0)
        faucet_sources = self.state.get("faucet_sources", {})
        has_data = bool(faucet_sources) or self.faucet_total > 0
        if not has_data:
            GLib.idle_add(lambda: self._update_faucet_ui(0))
        else:
            GLib.idle_add(lambda: self._update_faucet_ui(len(faucet_sources)))

    def _update_faucet_ui(self, active_sources: int):
        if active_sources > 0 or self.faucet_total > 0:
            self.faucet_total_label.get_style_context().remove_class("offline")
            self.faucet_total_label.get_style_context().add_class("profit")
            self.faucet_total_label.set_text(format_usd(self.faucet_total))
            sources = self.state.get("faucet_sources", {})
            if sources:
                names = ", ".join(sorted(sources.keys()))
            else:
                names = str(active_sources)
            self.faucet_src_label.set_text(names)
            self.faucet_src_label.get_style_context().remove_class("offline")
            self.faucet_src_label.get_style_context().add_class("neutral")
        else:
            self.faucet_total_label.set_text("No data")
            self.faucet_total_label.get_style_context().remove_class("profit")
            self.faucet_total_label.get_style_context().add_class("offline")
            self.faucet_src_label.set_text("--")
        self._update_net()

    def _update_net(self):
        daily = self.btc_solo_daily_est + self.ltc_daily_est + self.doge_daily_est
        cumulative = self.faucet_total + self.bot_balance
        self.net_total = cumulative
        net_val = self.net_total + daily

        self.net_label.set_text(format_usd(net_val))
        if net_val > 0:
            self.net_label.get_style_context().remove_class("loss")
            self.net_label.get_style_context().add_class("profit")
        elif net_val < 0:
            self.net_label.get_style_context().remove_class("profit")
            self.net_label.get_style_context().add_class("loss")
        else:
            self.net_label.get_style_context().remove_class("profit")
            self.net_label.get_style_context().remove_class("loss")
            self.net_label.get_style_context().add_class("neutral")


# ── Main ────────────────────────────────────────────────────────────────────────

def main():
    args = sys.argv[1:]

    if "--help" in args or "-h" in args or (args and args[0] == "help"):
        print("Crypto Profit Dashboard Widget")
        print("")
        print("Usage:")
        print("  profit-dashboard.py                    Run the desktop widget")
        print("  profit-dashboard.py faucet-log <source> <amount>")
        print("                                       Log a faucet earning")
        print("  profit-dashboard.py faucet-total [source]")
        print("                                       Show faucet totals")
        print("  profit-dashboard.py --help")
        print("")
        print("Data sources:")
        print(f"  BTC Solo Miner: cpuminer (SHA256d) -> solo.ckpool.org:3333")
        print(f"  LTC Miner: cpuminer (scrypt) -> ltc.viabtc.io:3333")
        print(f"  DOGE Miner: cpuminer (scrypt) -> zpool.ca:3433")
        print(f"  Bot:      {BOT_API_URL}  (Crypto Bot API)")
        print(f"  State:    {STATE_FILE}")
        return

    if args and args[0] == "faucet-log" and len(args) >= 3:
        source = args[1]
        try:
            amount = float(args[2])
        except ValueError:
            print(f"Error: amount must be a number, got '{args[2]}'")
            return
        state = load_state()
        if "faucet_sources" not in state:
            state["faucet_sources"] = {}
        if source in state["faucet_sources"]:
            state["faucet_sources"][source] += amount
        else:
            state["faucet_sources"][source] = amount
        state["faucet_total"] = sum(state["faucet_sources"].values())
        state["last_update"] = datetime.now().isoformat()
        save_state(state)
        print(f"Logged ${amount:.2f} from {source}")
        print(f"Total faucet earnings: ${state['faucet_total']:.2f}")
        return

    if args and args[0] == "faucet-total":
        state = load_state()
        sources = state.get("faucet_sources", {})
        if not sources:
            print("No faucet earnings logged yet.")
            print("Use: profit-dashboard.py faucet-log <source> <amount>")
            return
        print("Faucet Earnings:")
        for src, amt in sorted(sources.items()):
            print(f"  {src}: ${amt:.2f}")
        print(f"  Total: ${state.get('faucet_total', 0):.2f}")
        if "last_update" in state:
            print(f"  Last update: {state['last_update']}")
        return

    widget = ProfitDashboard()
    widget.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
