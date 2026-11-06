#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Diagnostic Script for Wild Hearts on Linux/Proton
# Checks: installation, prefix, EA App, GPU, drivers, config, known issues
# Usage: ./diagnose.sh [--full]

set -euo pipefail

STEAM_DIR="${HOME}/.local/share/Steam"
GAME_APPID="1938010"
COMPAT_DATA="${STEAM_DIR}/steamapps/compatdata/${GAME_APPID}"
PFX="${COMPAT_DATA}/pfx"
GAME_DIR="${STEAM_DIR}/steamapps/common/WILD HEARTS"
GAME_EXE="${GAME_DIR}/00_game/target_origin/ex/WILD HEARTS.exe"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

PASS=0
WARN=0
FAIL=0

pass() { echo -e "  ${GREEN}[PASS]${NC} $1"; PASS=$((PASS + 1)); }
warn() { echo -e "  ${YELLOW}[WARN]${NC} $1"; WARN=$((WARN + 1)); }
fail() { echo -e "  ${RED}[FAIL]${NC} $1"; FAIL=$((FAIL + 1)); }
info() { echo -e "  ${CYAN}[INFO]${NC} $1"; }
header() { echo -e "\n${CYAN}=== $1 ===${NC}"; }

check_system() {
    header "System Information"

    # OS
    if [[ -f /etc/os-release ]]; then
        . /etc/os-release
        info "OS: $PRETTY_NAME"
    fi

    # Kernel
    info "Kernel: $(uname -r)"

    # CPU
    local cpu_model=$(grep "model name" /proc/cpuinfo | head -1 | cut -d: -f2 | xargs)
    local cpu_cores=$(nproc)
    info "CPU: $cpu_model ($cpu_cores cores)"

    # RAM
    local ram_kb=$(grep MemTotal /proc/meminfo | awk '{print $2}')
    local ram_gb=$((ram_kb / 1024 / 1024))
    info "RAM: ${ram_gb}GB"
    if [[ $ram_gb -lt 16 ]]; then
        warn "16GB+ recommended for Wild Hearts"
    else
        pass "RAM meets requirement"
    fi

    # Swap
    local swap_total=$(grep SwapTotal /proc/meminfo | awk '{print $2}')
    local swap_gb=$((swap_total / 1024 / 1024))
    info "Swap: ${swap_gb}GB"
}

check_gpu() {
    header "GPU & Graphics"

    if command -v nvidia-smi &>/dev/null; then
        local gpu_name=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -1)
        local gpu_driver=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader 2>/dev/null | head -1)
        local gpu_vram=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader 2>/dev/null | head -1)
        info "GPU: $gpu_name"
        info "Driver: $gpu_driver"
        info "VRAM: $gpu_vram"

        # Check driver version is recent enough
        local driver_major=$(echo "$gpu_driver" | cut -d. -f1)
        if [[ "$driver_major" -ge 535 ]]; then
            pass "Nvidia driver version OK"
        else
            warn "Nvidia driver $gpu_driver - 535+ recommended for best Proton support"
        fi
    elif lspci 2>/dev/null | grep -qi "vga\|3d\|display"; then
        local gpu_info=$(lspci | grep -i "vga\|3d\|display" | head -1)
        info "GPU: $gpu_info"

        if echo "$gpu_info" | grep -qi "amd\|radeon"; then
            info "AMD GPU detected - ensure Mesa is up to date"
            if command -v vulkaninfo &>/dev/null; then
                pass "Vulkan available"
            else
                fail "vulkaninfo not found - install vulkan-tools"
            fi
        fi
    else
        fail "No GPU detected"
    fi

    # Vulkan
    if command -v vulkaninfo &>/dev/null; then
        local vulkan_ver=$(vulkaninfo --summary 2>/dev/null | grep "Vulkan Instance Version" | awk '{print $NF}')
        info "Vulkan: $vulkan_ver"
        pass "Vulkan available"
    else
        warn "vulkaninfo not available"
    fi

    # GLX
    if command -v glxinfo &>/dev/null; then
        local gl_renderer=$(glxinfo 2>/dev/null | grep "OpenGL renderer" | cut -d: -f2 | xargs)
        info "GL Renderer: $gl_renderer"
        pass "OpenGL available"
    fi
}

check_steam() {
    header "Steam Installation"

    if [[ ! -d "$STEAM_DIR" ]]; then
        fail "Steam directory not found: $STEAM_DIR"
        return
    fi
    pass "Steam directory exists"

    # Check Steam is running
    if pgrep -x steam &>/dev/null || pgrep -f "steam -srt" &>/dev/null; then
        pass "Steam is running"
    else
        warn "Steam does not appear to be running"
    fi

    # Check Proton versions
    local proton_dir="${STEAM_DIR}/steamapps/common/Proton - Experimental"
    if [[ -d "$proton_dir" ]]; then
        pass "Proton Experimental installed"
    else
        warn "Proton Experimental not found"
    fi

    local proton_9=$(find "${STEAM_DIR}/steamapps/common/" -maxdepth 1 -name "Proton 9*" -type d 2>/dev/null | head -1)
    if [[ -n "$proton_9" ]]; then
        pass "Proton 9.x installed"
    else
        info "Proton 9.x not found - Proton Experimental is fine"
    fi
}

check_game() {
    header "Wild Hearts Installation"

    if [[ ! -d "$GAME_DIR" ]]; then
        fail "Game directory not found: $GAME_DIR"
        return
    fi
    pass "Game directory exists"

    # Check game files
    if [[ -f "$GAME_EXE" ]]; then
        local exe_size=$(ls -lh "$GAME_EXE" | awk '{print $5}')
        pass "Game executable found ($exe_size)"
    else
        fail "Game executable not found: $GAME_EXE"
    fi

    # Check trial exe
    local trial_exe="${GAME_DIR}/00_game/target_origin/ex/WILD HEARTS_Trial.exe"
    if [[ -f "$trial_exe" ]]; then
        info "Trial executable present"
    fi

    # Check EA installer
    local ea_installer="${GAME_DIR}/__Installer/EAapp/redist/internal/EAappInstaller.exe"
    if [[ -f "$ea_installer" ]]; then
        pass "EA App installer present"
    else
        fail "EA App installer missing - verify game files"
    fi

    # Check game manifest
    local manifest="${STEAM_DIR}/steamapps/appmanifest_${GAME_APPID}.acf"
    if [[ -f "$manifest" ]]; then
        local buildid=$(grep "buildid" "$manifest" | awk '{print $2}' | tr -d '"')
        local stateflags=$(grep "StateFlags" "$manifest" | awk '{print $2}' | tr -d '"')
        info "Build ID: $buildid"
        info "State Flags: $stateflags"

        case "$stateflags" in
            4) pass "Game fully installed" ;;
            1) warn "Game needs update" ;;
            *) warn "Game state: $stateflags (may need attention)" ;;
        esac
    fi
}

check_prefix() {
    header "Proton Prefix"

    if [[ ! -d "$COMPAT_DATA" ]]; then
        fail "No compat data: $COMPAT_DATA"
        return
    fi
    pass "Compat data directory exists"

    if [[ ! -d "$PFX" ]]; then
        fail "No Proton prefix: $PFX"
        return
    fi
    pass "Proton prefix exists"

    # Check prefix config
    local config_info="${COMPAT_DATA}/config_info"
    if [[ -f "$config_info" ]]; then
        local proton_ver=$(head -1 "$config_info")
        info "Prefix Proton version: $proton_ver"
    fi

    # Check version file
    local version_file="${COMPAT_DATA}/version"
    if [[ -f "$version_file" ]]; then
        info "Prefix version: $(cat "$version_file")"
    fi

    # Check registry files
    for reg in system.reg user.reg userdef.reg; do
        if [[ -f "${PFX}/${reg}" ]]; then
            local reg_size=$(ls -lh "${PFX}/${reg}" | awk '{print $5}')
            pass "$reg exists ($reg_size)"
        else
            warn "$reg missing"
        fi
    done

    # Check drive_c
    if [[ -d "${PFX}/drive_c" ]]; then
        pass "Windows drive_c exists"
    else
        fail "Windows drive_c missing"
    fi
}

check_ea_app() {
    header "EA App Status"

    # Check for EA Desktop in prefix
    local ea_desktop="${PFX}/drive_c/Program Files/Electronic Arts/EA Desktop"
    if [[ -d "$ea_desktop" ]]; then
        pass "EA Desktop installed in prefix"
        if [[ -f "${ea_desktop}/EADesktop.exe" ]]; then
            pass "EADesktop.exe present"
        else
            warn "EADesktop.exe missing"
        fi
    else
        warn "EA Desktop not installed in prefix"
        info "Will install on first game launch"
    fi

    # Check for EA processes
    local ea_procs=$(pgrep -c -f "EA\|EADesktop\|Origin" 2>/dev/null || echo "0")
    if [[ "$ea_procs" -gt 0 ]]; then
        info "$ea_procs EA-related process(es) running"
    else
        pass "No stale EA processes"
    fi

    # Check EA cache
    local ea_cache="${PFX}/drive_c/users/steamuser/AppData/Local/EADesktop"
    if [[ -d "$ea_cache" ]]; then
        local cache_size=$(du -sh "$ea_cache" 2>/dev/null | cut -f1)
        info "EA cache size: $cache_size"
    fi
}

check_shader_cache() {
    header "Shader Cache"

    local cache_dir="${STEAM_DIR}/steamapps/shadercache/${GAME_APPID}"
    if [[ -d "$cache_dir" ]]; then
        local cache_size=$(du -sh "$cache_dir" 2>/dev/null | cut -f1)
        info "Shader cache: $cache_size"

        if [[ -d "${cache_dir}/fozpipelinesv6" ]]; then
            pass "Shader pipeline cache exists"
        else
            warn "Shader pipeline cache missing - will compile on launch"
        fi
    else
        warn "No shader cache - expect compilation stutter on first launch"
    fi
}

check_known_issues() {
    header "Known Issues Check"

    # Check if game has been launched (based on registry)
    local user_reg="${PFX}/user.reg"
    if [[ -f "$user_reg" ]]; then
        if grep -q "KOEI\|WILD HEARTS" "$user_reg" 2>/dev/null; then
            pass "Game registry entries present (previously launched)"
        else
            warn "No game registry entries - may not have been launched yet"
        fi
    fi

    # Check for OneDrive (can interfere)
    local onedrive="${PFX}/drive_c/users/steamuser/OneDrive"
    if [[ -d "$onedrive" ]]; then
        warn "OneDrive folder detected - can cause issues"
        info "  Disable OneDrive sync in Windows settings inside the prefix"
    fi

    # Check for Bitdefender-style AV (not applicable on Linux, but documenting)
    info "No Windows AV to conflict (Linux native)"

    # Check disk space
    local game_size_gb=76
    local avail_gb=$(df -BG "$STEAM_DIR" | tail -1 | awk '{print $4}' | tr -d 'G')
    if [[ "$avail_gb" -lt "$game_size_gb" ]]; then
        warn "Low disk space: ${avail_gb}GB available, ~${game_size_gb}GB game size"
    else
        pass "Disk space OK: ${avail_gb}GB available"
    fi

    # Check for common Wine/Proton issues
    if [[ -f "${PFX}/drive_c/windows/system32/ntdll.dll" ]]; then
        pass "Wine ntdll present"
    else
        warn "Wine ntdll missing - prefix may be corrupted"
    fi
}

check_eac() {
    header "EasyAntiCheat Status"

    # EAC is the reason co-op doesn't work
    local eac_files=$(find "$GAME_DIR" -iname "*easyanticheat*" -o -iname "*eac*" 2>/dev/null | head -5)
    if [[ -n "$eac_files" ]]; then
        info "EAC files found in game directory"
    fi

    info "Online co-op: BROKEN (EAC not opted-in for Linux by EA/Koei Tecmo)"
    info "Solo play: WORKS (no EAC required)"
    info "This is a developer-level issue - no workaround available"
}

print_report() {
    echo ""
    echo -e "${CYAN}============================================${NC}"
    echo -e "${CYAN}  Diagnostic Report Summary${NC}"
    echo -e "${CYAN}============================================${NC}"
    echo ""
    echo -e "  ${GREEN}Passed: ${PASS}${NC}"
    echo -e "  ${YELLOW}Warnings: ${WARN}${NC}"
    echo -e "  ${RED}Failed: ${FAIL}${NC}"
    echo ""

    if [[ $FAIL -eq 0 ]]; then
        echo -e "${GREEN}  System looks ready to play Wild Hearts!${NC}"
        if [[ $WARN -gt 0 ]]; then
            echo -e "${YELLOW}  ($WARN warning(s) - minor issues, should still work)${NC}"
        fi
    else
        echo -e "${RED}  $FAIL critical issue(s) found that may prevent the game from running${NC}"
    fi

    echo ""
    echo -e "${CYAN}Quick fixes:${NC}"
    echo "  ./ea-fix.sh     - Fix EA App issues"
    echo "  ./perf-fix.sh   - Optimize performance"
    echo "  ./wh-launch.sh  - Launch with all fixes applied"
    echo ""
}

main() {
    echo -e "${CYAN}Wild Hearts - Linux Diagnostic Tool${NC}"

    check_system
    check_gpu
    check_steam
    check_game
    check_prefix
    check_ea_app
    check_shader_cache
    check_known_issues
    check_eac
    print_report
}

main "$@"
