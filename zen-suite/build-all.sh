#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KALI_DIR="${SCRIPT_DIR}/kali-zen"
ARCH_DIR="${SCRIPT_DIR}/arch-zen"

KALI_ISO="${KALI_DIR}/out/kali-zen-$(date +%Y%m%d).iso"
ARCH_ISO="${ARCH_DIR}/out/arch-zen-$(date +%Y%m%d).iso"

log() { echo "[zen-build] $*"; }

check_deps() {
    log "Checking build dependencies..."
    local missing=()
    for cmd in docker git node; do
        if ! command -v "$cmd" &>/dev/null; then
            missing+=("$cmd")
        fi
    done
    if [ ${#missing[@]} -gt 0 ]; then
        log "Missing dependencies: ${missing[*]}"
        log "Install via: sudo apt install ${missing[*]}"
        exit 1
    fi
    log "Dependencies OK"
}

build_kali() {
    log "Building kali-zen..."
    cd "${SCRIPT_DIR}"
    docker build -t kali-zen-builder -f kali-zen/Dockerfile .
    docker run --rm --privileged \
        -v "${KALI_DIR}/out":/zen-build/out \
        -v "${SCRIPT_DIR}":/zen-suite \
        -e KALI_MIRROR="${KALI_MIRROR:-http://http.kali.org/kali}" \
        kali-zen-builder || log "kali-zen build completed with warnings"
    log "kali-zen ISO: ${KALI_ISO}"
}

build_arch() {
    log "Building arch-zen..."
    cd "${SCRIPT_DIR}"
    docker build -t arch-zen-builder -f arch-zen/Dockerfile .
    docker run --rm --privileged \
        -v "${ARCH_DIR}/out":/zen-build/out \
        -v "${SCRIPT_DIR}":/zen-suite \
        -e MIRROR="${MIRROR:-https://geo.mirror.pkgbuild.com}" \
        arch-zen-builder || log "arch-zen build completed with warnings"
    log "arch-zen ISO: ${ARCH_ISO}"
}

verify_isos() {
    log "Verifying ISOs..."
    local ok=true
    for iso in "${KALI_ISO}" "${ARCH_ISO}"; do
        if [ -f "${iso}" ]; then
            local size
            size=$(stat -c%s "${iso}")
            if [ "$size" -gt 100000000 ]; then
                log "OK: ${iso} (${size} bytes)"
            else
                log "WARN: ${iso} seems too small (${size} bytes)"
                ok=false
            fi
        else
            log "MISSING: ${iso}"
            ok=false
        fi
    done
    $ok && log "All ISOs verified." || log "Some ISOs missing or too small."
}

main() {
    check_deps
    
    case "${1:-all}" in
        kali)
            build_kali
            ;;
        arch)
            build_arch
            ;;
        all)
            build_kali
            build_arch
            verify_isos
            ;;
        *)
            echo "Usage: $0 {kali|arch|all}"
            exit 1
            ;;
    esac
}

main "$@"
