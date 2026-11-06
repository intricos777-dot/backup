#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Wild Hearts Launcher with all fixes applied
# Applies EA fix, performance fixes, and launches the game
# Usage: ./wh-launch.sh [--diagnose] [--fix-ea] [--fix-perf [low|mid|high|auto]]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STEAM_DIR="${HOME}/.local/share/Steam"
GAME_APPID="1938010"
GAME_DIR="${STEAM_DIR}/steamapps/common/WILD HEARTS"
COMPAT_DATA="${STEAM_DIR}/steamapps/compatdata/${GAME_APPID}"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

log() { echo -e "${GREEN}[WH]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
err() { echo -e "${RED}[ERROR]${NC} $1"; }

preflight_checks() {
    if ! pgrep -x steam &>/dev/null && ! pgrep -f "steam -srt" &>/dev/null; then
        err "Steam is not running. Please start Steam first."
        exit 1
    fi

    if [[ ! -d "$GAME_DIR" ]]; then
        err "Wild Hearts not installed"
        exit 1
    fi

    if [[ ! -d "$COMPAT_DATA" ]]; then
        warn "No Proton prefix - will be created on first launch"
    fi
}

kill_stale_ea() {
    log "Checking for stale EA processes..."
    local killed=0

    for pattern in "EADesktop" "EABackgroundService" "EAappInstaller"; do
        while IFS= read -r pid; do
            if [[ -n "$pid" ]]; then
                local cmdline
                cmdline=$(tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null || echo "")
                if echo "$cmdline" | grep -qi "$pattern"; then
                    log "  Killing stale $pattern (PID $pid)"
                    kill "$pid" 2>/dev/null || true
                    sleep 1
                    kill -9 "$pid" 2>/dev/null || true
                    killed=$((killed + 1))
                fi
            fi
        done < <(pgrep -f "$pattern" 2>/dev/null || true)
    done

    if [[ $killed -gt 0 ]]; then
        log "Killed $killed stale process(es)"
        sleep 1
    fi
}

apply_performance_tweaks() {
    log "Applying performance tweaks..."

    local compat="${STEAM_DIR}/steamapps/compatdata/${GAME_APPID}"

    if [[ ! -d "$compat" ]]; then
        warn "No compat data dir - configs will be created on first launch"
        return 0
    fi

    local pfx="${compat}/pfx"

    # DXVK config
    cat > "${compat}/dxvk.conf" << 'EOF'
dxvk.enableAsync = true
dxgi.maxFrameLatency = 1
d3d11.maxFrameLatency = 1
dxvk.nvapi = true
dxvk.shrinkNvidiaHvvHeap = true
dxvk.hud = 0
EOF

    # VKD3D config
    cat > "${compat}/vkd3d.conf" << 'EOF'
dxr11.enabled = false
EOF

    # Disable EA overlay in registry (with duplicate guard)
    if [[ -f "${pfx}/user.reg" ]]; then
        local marker="# WH-LINUX-FIX:EA-OVERLAY-DISABLED"
        if ! grep -q "$marker" "${pfx}/user.reg" 2>/dev/null; then
            cat >> "${pfx}/user.reg" << REGEOF

${marker}
[Software\\\\Wine\\\\DllOverrides] 1700000000
#time=deadbeef
"dbghelp"="native,builtin"
REGEOF
            log "  EA overlay disabled"
        else
            log "  EA overlay already disabled"
        fi
    fi

    log "  Performance tweaks applied"
}

launch_game() {
    log "Launching Wild Hearts via Steam..."

    local launched=false
    if xdg-open "steam://rungameid/${GAME_APPID}" 2>/dev/null; then
        launched=true
    elif steam "steam://rungameid/${GAME_APPID}" 2>/dev/null; then
        launched=true
    fi

    if [[ "$launched" == "true" ]]; then
        log "Game launch initiated"
    else
        err "Could not launch via Steam URI - please launch from Steam client"
        return 1
    fi

    echo ""
    echo -e "${CYAN}If the EA App opens:${NC}"
    echo "  1. Sign in with your EA account"
    echo "  2. After sign-in, the game will launch"
    echo "  3. You only need to sign in once"
    echo ""
    echo -e "${CYAN}First launch tips:${NC}"
    echo "  - Let the game idle at title screen for 10 minutes"
    echo "  - This allows shader compilation to complete"
    echo "  - Configure graphics settings in-game"
    echo ""
}

show_usage() {
    echo "Wild Hearts Linux Launcher"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  (no args)              Apply fixes and launch game"
    echo "  --diagnose             Run full diagnostic check"
    echo "  --fix-ea               Fix EA App issues only"
    echo "  --fix-perf [PROFILE]   Apply performance fixes only"
    echo "  --help                 Show this help"
    echo ""
    echo "Profiles: low, mid, high, auto (default)"
    echo ""
}

main() {
    case "${1:-}" in
        --help|-h)
            show_usage
            exit 0
            ;;
        --diagnose)
            bash "${SCRIPT_DIR}/diagnose.sh"
            exit 0
            ;;
        --fix-ea)
            bash "${SCRIPT_DIR}/ea-fix.sh"
            exit 0
            ;;
        --fix-perf)
            bash "${SCRIPT_DIR}/perf-fix.sh" "${2:-auto}"
            exit 0
            ;;
        "")
            echo -e "${CYAN}Wild Hearts Linux Fix Launcher${NC}"
            echo ""
            preflight_checks
            kill_stale_ea
            apply_performance_tweaks
            launch_game
            ;;
        *)
            err "Unknown option: $1"
            show_usage
            exit 1
            ;;
    esac
}

main "$@"
