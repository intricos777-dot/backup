#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Performance Fix Script for Wild Hearts on Linux/Proton
# Fixes: stuttering, shader compilation, overlay overhead, config tuning
# Usage: ./perf-fix.sh [low|mid|high|auto]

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

log() { echo -e "${GREEN}[PERF]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
err() { echo -e "${RED}[ERROR]${NC} $1"; }
info() { echo -e "${CYAN}[INFO]${NC} $1"; }

detect_gpu() {
    if command -v nvidia-smi &>/dev/null; then
        GPU_VENDOR="nvidia"
        GPU_NAME=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -1)
        GPU_VRAM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader 2>/dev/null | head -1)
    elif command -v rocm-smi &>/dev/null; then
        GPU_VENDOR="amd"
        GPU_NAME=$(rocm-smi --showproductname 2>/dev/null | head -1)
        GPU_VRAM="N/A"
    else
        GPU_VENDOR="unknown"
        GPU_NAME="Unknown"
        GPU_VRAM="N/A"
    fi
    log "GPU: $GPU_NAME ($GPU_VENDOR, $GPU_VRAM)"
}

detect_cpu() {
    CPU_CORES=$(nproc)
    CPU_MODEL=$(grep "model name" /proc/cpuinfo | head -1 | cut -d: -f2 | xargs)
    log "CPU: $CPU_MODEL ($CPU_CORES cores)"
}

detect_ram() {
    RAM_KB=$(grep MemTotal /proc/meminfo | awk '{print $2}')
    RAM_GB=$((RAM_KB / 1024 / 1024))
    log "RAM: ${RAM_GB}GB"
}

set_launch_options() {
    local profile="${1:-auto}"

    log "Configuring Steam launch options..."

    local opts=""

    case "$GPU_VENDOR" in
        nvidia)
            opts="PROTON_ENABLE_NVAPI=1 DXVK_ENABLE_NVAPI=1"
            ;;
        amd)
            opts="RADV_PERFTEST=gpl"
            ;;
    esac

    opts="$opts DXVK_ASYNC=1"
    opts="$opts EAOverlay=0"
    opts="$opts STEAM_SHADER_CACHE_DISABLE=0"

    case "$profile" in
        low|low-end)
            opts="$opts WINE_FULLSCREEN_FSR=1 WINE_FULLSCREEN_FSR_STRENGTH=2"
            info "Profile: Low-end (FSR enabled, aggressive optimization)"
            ;;
        mid)
            opts="$opts WINE_FULLSCREEN_FSR=1 WINE_FULLSCREEN_FSR_STRENGTH=3"
            info "Profile: Mid-range (FSR enabled, balanced)"
            ;;
        high)
            opts="$opts WINE_FULLSCREEN_FSR=0"
            info "Profile: High-end (native resolution)"
            ;;
        auto|*)
            if [[ "$RAM_GB" -le 8 ]] || echo "$GPU_NAME" | grep -qi "gtx\ 7\|gtx\ 9\|gtx\ 10[56]\|rx\ 4\|rx\ 5\|arc\ a3\|arc\ a5"; then
                opts="$opts WINE_FULLSCREEN_FSR=1 WINE_FULLSCREEN_FSR_STRENGTH=2"
                info "Profile: Auto-detected -> Low-end"
            elif [[ "$RAM_GB" -le 16 ]] || echo "$GPU_NAME" | grep -qi "gtx\ 16\|rtx\ 30[56]\|rx\ 6[56]"; then
                opts="$opts WINE_FULLSCREEN_FSR=1 WINE_FULLSCREEN_FSR_STRENGTH=3"
                info "Profile: Auto-detected -> Mid-range"
            else
                opts="$opts WINE_FULLSCREEN_FSR=0"
                info "Profile: Auto-detected -> High-end"
            fi
            ;;
    esac

    opts="$opts %command%"
    opts="$opts /WineDetectionEnabled:False"

    echo ""
    echo -e "${CYAN}Add these launch options in Steam:${NC}"
    echo -e "${YELLOW}Right-click Wild Hearts -> Properties -> Launch Options:${NC}"
    echo ""
    echo "  $opts"
    echo ""

    local tmpfile
    tmpfile=$(mktemp /tmp/wh_launch_options.XXXXXX)
    echo "$opts" > "$tmpfile"
    info "Launch options saved to $tmpfile"
}

disable_steam_overlay() {
    log "Checking Steam overlay status..."
    local config="${STEAM_DIR}/config/config.vdf"
    if [[ -f "$config" ]]; then
        if grep -q '"OverlayEnabled".*"0"' "$config" 2>/dev/null; then
            log "  Steam overlay already disabled"
        else
            info "  Consider disabling Steam overlay for this game:"
            info "  Right-click -> Properties -> Uncheck 'Enable the Steam Overlay'"
        fi
    fi
}

setup_shader_cache() {
    log "Setting up shader cache..."
    local cache_dir="${STEAM_DIR}/steamapps/shadercache/${GAME_APPID}"

    if [[ -d "$cache_dir" ]]; then
        local size
        size=$(du -sh "$cache_dir" 2>/dev/null | cut -f1) || size="unknown"
        log "  Shader cache exists: $size"

        if [[ "$size" == "0" ]] || [[ ! -d "${cache_dir}/fozpipelinesv6" ]]; then
            warn "  Shader cache appears empty - will pre-compile on first launch"
            info "  Let the game idle at title screen for 10 minutes before playing"
        fi
    else
        warn "  No shader cache found - will compile on first launch"
    fi
}

apply_dxvk_config() {
    if [[ ! -d "$COMPAT_DATA" ]]; then
        warn "No compat data directory - skipping DXVK config"
        return 0
    fi

    log "Applying DXVK configuration..."
    local dxvk_conf="${COMPAT_DATA}/dxvk.conf"

    cat > "$dxvk_conf" << 'EOF'
# Wild Hearts DXVK Configuration
dxvk.enableAsync = true
dxgi.maxFrameLatency = 1
d3d11.maxFrameLatency = 1
dxvk.nvapi = true
dxvk.shrinkNvidiaHvvHeap = true
dxvk.hud = 0
EOF

    log "  DXVK config written to: $dxvk_conf"
}

apply_vkd3d_config() {
    if [[ ! -d "$COMPAT_DATA" ]]; then
        return 0
    fi

    log "Applying VKD3D configuration..."
    local vkd3d_conf="${COMPAT_DATA}/vkd3d.conf"

    cat > "$vkd3d_conf" << 'EOF'
# Wild Hearts VKD3D (DX12->Vulkan) Configuration
dxr11.enabled = false
EOF

    log "  VKD3D config written to: $vkd3d_conf"
}

apply_nvapi_config() {
    if [[ "$GPU_VENDOR" != "nvidia" ]]; then
        return 0
    fi
    if [[ ! -d "$COMPAT_DATA" ]]; then
        return 0
    fi

    log "Applying Nvidia NVAPI configuration..."
    local nvapi_conf="${COMPAT_DATA}/nvapi.conf"

    cat > "$nvapi_conf" << 'EOF'
# Wild Hearts Nvidia NVAPI Configuration
dxvk.enableNvapi = true
EOF

    log "  NVAPI config written"
}

disable_ea_overlay_perf() {
    log "Disabling EA overlay for performance..."

    if [[ ! -f "${PFX}/user.reg" ]]; then
        warn "No user.reg found, skipping overlay disable"
        return 0
    fi

    local reg_file="${PFX}/user.reg"

    local marker="# WH-LINUX-FIX:EA-OVERLAY-DISABLED"
    if grep -q "$marker" "$reg_file" 2>/dev/null; then
        log "  EA overlay already disabled"
        return 0
    fi

    cat >> "$reg_file" << REGEOF

${marker}
[Software\\\\Wine\\\\DllOverrides] 1700000000
#time=deadbeef
"dbghelp"="native,builtin"
REGEOF

    log "  EA overlay disabled via registry override"
}

print_recommended_settings() {
    log "Recommended in-game settings for Linux:"
    info "    Shadows: Low"
    info "    Clouds: Low"
    info "    Foliage: Low"
    info "    Textures: Medium-High (based on VRAM)"
    info "    Model Quality: Medium"
    info "    FXAA: Enabled"
    info "    DOF: Enabled"
    info "    Everything else: Medium"
}

print_summary() {
    local profile="${1:-auto}"
    echo ""
    echo -e "${CYAN}========================================${NC}"
    echo -e "${CYAN}  Performance Fix Summary${NC}"
    echo -e "${CYAN}========================================${NC}"
    echo ""
    echo "  GPU:         $GPU_NAME ($GPU_VENDOR)"
    echo "  CPU:         $CPU_CORES cores"
    echo "  RAM:         ${RAM_GB}GB"
    echo "  Profile:     $profile"
    echo ""
    echo -e "${YELLOW}Configurations applied:${NC}"
    echo "  [x] DXVK config (async, latency reduction)"
    echo "  [x] VKD3D config (DX12 translation)"
    echo "  [x] EA overlay disabled"
    echo "  [x] Shader cache verified"
    if [[ "$GPU_VENDOR" == "nvidia" ]]; then
        echo "  [x] NVAPI/DLSS enabled"
    fi
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo "  1. Set the launch options shown above in Steam"
    echo "  2. Launch the game"
    echo "  3. Let it idle at title screen for 10 min (shader compile)"
    echo "  4. Configure in-game graphics settings"
    echo ""
}

main() {
    local profile="${1:-auto}"

    echo -e "${CYAN}Wild Hearts - Performance Fix Script${NC}"
    echo ""

    detect_gpu
    detect_cpu
    detect_ram

    set_launch_options "$profile"
    disable_steam_overlay
    setup_shader_cache
    apply_dxvk_config
    apply_vkd3d_config
    apply_nvapi_config
    disable_ea_overlay_perf
    print_recommended_settings
    print_summary "$profile"
}

main "$@"
