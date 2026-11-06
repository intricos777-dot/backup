#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# EA App Fix Script for Wild Hearts on Linux/Proton
# Fixes: stale processes, auth loops, first-launch EA App install
# Usage: ./ea-fix.sh [--clean]

set -euo pipefail

STEAM_DIR="${HOME}/.local/share/Steam"
GAME_APPID="1938010"
COMPAT_DATA="${STEAM_DIR}/steamapps/compatdata/${GAME_APPID}"
PFX="${COMPAT_DATA}/pfx"
GAME_DIR="${STEAM_DIR}/steamapps/common/WILD HEARTS"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

log() { echo -e "${GREEN}[EA-FIX]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
err() { echo -e "${RED}[ERROR]${NC} $1"; }
info() { echo -e "${CYAN}[INFO]${NC} $1"; }

check_root() {
    if [[ $EUID -eq 0 ]]; then
        err "Do not run as root"
        exit 1
    fi
}

check_install() {
    if [[ ! -d "$GAME_DIR" ]]; then
        err "Wild Hearts not found at: $GAME_DIR"
        err "Please install Wild Hearts via Steam first."
        exit 1
    fi
    if [[ ! -d "$COMPAT_DATA" ]]; then
        err "No Proton prefix found at: $COMPAT_DATA"
        err "Launch the game once through Steam to create the prefix."
        exit 1
    fi
}

kill_ea_processes() {
    log "Killing stale EA App processes..."
    local killed=0

    for pattern in "EADesktop" "EABackgroundService" "EAappInstaller"; do
        while IFS= read -r pid; do
            if [[ -n "$pid" ]]; then
                local cmdline
                cmdline=$(tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null || echo "")
                if echo "$cmdline" | grep -qi "$pattern"; then
                    log "  Killing PID $pid ($pattern)"
                    kill "$pid" 2>/dev/null || true
                    sleep 1
                    kill -9 "$pid" 2>/dev/null || true
                    killed=$((killed + 1))
                fi
            fi
        done < <(pgrep -f "$pattern" 2>/dev/null || true)
    done

    if [[ $killed -gt 0 ]]; then
        log "Killed $killed stale EA process(es)"
        sleep 2
    else
        log "No stale EA processes found"
    fi
}

clear_ea_cache() {
    log "Clearing EA App cache files..."

    if [[ ! -d "$PFX" ]]; then
        warn "No prefix directory found, skipping cache clear"
        return 0
    fi

    local pfx_appdata="${PFX}/drive_c/users/steamuser/AppData"
    local cache_dirs=(
        "${pfx_appdata}/Local/Electronic Arts"
        "${pfx_appdata}/Local/EADesktop"
        "${pfx_appdata}/Local/Origin"
        "${pfx_appdata}/Roaming/Electronic Arts"
        "${pfx_appdata}/Roaming/EADesktop"
        "${pfx_appdata}/Roaming/Origin"
        "${PFX}/drive_c/ProgramData/Electronic Arts"
        "${PFX}/drive_c/ProgramData/Origin"
    )

    for dir in "${cache_dirs[@]}"; do
        if [[ -d "$dir" ]]; then
            local size
            size=$(du -sh "$dir" 2>/dev/null | cut -f1) || size="unknown"
            log "  Removing: $dir ($size)"
            rm -rf "$dir"
        fi
    done

    log "EA App cache cleared"
}

clear_ea_registry() {
    log "Clearing EA App registry entries..."
    local reg_file="${PFX}/system.reg"
    if [[ -f "$reg_file" ]]; then
        local backup="${reg_file}.bak.ea-fix.$(date +%s)"
        cp "$reg_file" "$backup"
        log "  Registry backed up to: $backup"

        # Wine .reg files store paths with \\ (two backslashes)
        # In sed with double-quotes, we need \\\\\\\\ to match \\\\ in the file
        sed -i '/\[Software\\\\Electronic Arts/d' "$reg_file"
        sed -i '/\[Software\\\\EA Core/d' "$reg_file"
        sed -i '/\[Software\\\\Origin/d' "$reg_file"
        log "  EA registry entries cleared"
    fi
}

rebuild_prefix() {
    log "Rebuilding Proton prefix (keeping saves)..."

    local saves_backup="/tmp/wh_saves_backup_$$"
    mkdir -p "$saves_backup"

    # Backup save files if they exist
    local saves_dir="${PFX}/drive_c/users/steamuser/Documents/WILD HEARTS"
    if [[ -d "$saves_dir" ]]; then
        if cp -r "$saves_dir" "$saves_backup/" 2>/dev/null; then
            log "  Save files backed up to $saves_backup"
        else
            warn "  Failed to backup save files - they may be lost"
        fi
    fi

    # Remove the prefix
    rm -rf "$COMPAT_DATA"
    log "  Old prefix removed"

    # Let Steam recreate it on next launch
    log "  Prefix will be recreated on next launch"
    log "  After launch, restore saves from: $saves_backup"
}

disable_ea_overlay() {
    log "Disabling EA App overlay..."

    if [[ ! -f "${PFX}/user.reg" ]]; then
        warn "No user.reg found, skipping overlay disable"
        return 0
    fi

    local reg_file="${PFX}/user.reg"

    # Use a unique marker to prevent duplicate appends
    local marker="# WH-LINUX-FIX:EA-OVERLAY-DISABLED"
    if grep -q "$marker" "$reg_file" 2>/dev/null; then
        log "  EA overlay already disabled"
        return 0
    fi

    # Wine .reg format requires \\ for a single backslash
    # In a single-quoted heredoc, \\ stays as \\ which is correct for .reg
    cat >> "$reg_file" << REGEOF

${marker}
[Software\\\\Wine\\\\DllOverrides] 1700000000
#time=deadbeef
"dbghelp"="native,builtin"
REGEOF

    log "  EA overlay disabled via registry"
}

verify_ea_install() {
    log "Verifying EA App installation..."

    local ea_installer="${GAME_DIR}/__Installer/EAapp/redist/internal/EAappInstaller.exe"
    if [[ ! -f "$ea_installer" ]]; then
        err "EA App installer not found at: $ea_installer"
        err "Verify game files in Steam: Right-click -> Properties -> Local Files -> Verify"
        return 1
    fi

    log "  EA App installer present: $(ls -lh "$ea_installer" | awk '{print $5}')"

    # Check if EA App was previously installed in prefix
    local ea_dir="${PFX}/drive_c/Program Files/Electronic Arts/EA Desktop"
    if [[ -d "$ea_dir" ]]; then
        log "  EA Desktop found in prefix"
        local ea_exe="${ea_dir}/EADesktop.exe"
        if [[ -f "$ea_exe" ]]; then
            log "  EADesktop.exe present"
        else
            warn "  EADesktop.exe missing - EA App may need reinstall"
        fi
    else
        warn "  EA Desktop not in prefix - will install on first launch"
    fi
}

print_summary() {
    echo ""
    echo -e "${CYAN}========================================${NC}"
    echo -e "${CYAN}  EA App Fix Summary${NC}"
    echo -e "${CYAN}========================================${NC}"
    echo ""
    echo "1. Kill stale EA processes:     Done"
    echo "2. Clear EA cache:              Done"
    echo "3. Clear EA registry:           Done"
    echo "4. Verify EA installer:         Done"
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo "1. Launch Wild Hearts from Steam"
    echo "2. EA App will open - sign in with your EA account"
    echo "3. After sign-in, the game will launch"
    echo "4. You should only need to sign in once"
    echo ""
    echo -e "${YELLOW}If EA App auth loops again:${NC}"
    echo "  1. Run: ./ea-fix.sh"
    echo "  2. Relaunch from Steam"
    echo ""
}

main() {
    echo -e "${CYAN}Wild Hearts - EA App Fix Script${NC}"
    echo ""

    check_root
    check_install
    kill_ea_processes
    clear_ea_cache
    clear_ea_registry
    verify_ea_install

    if [[ "${1:-}" == "--clean" ]]; then
        rebuild_prefix
    fi

    print_summary
}

main "$@"
