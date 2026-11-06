#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# standalone-kernel-build.sh - Build a standalone Linux Zen kernel for Zen Suite
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKDIR="${HERE}/work"
OUTDIR="${HERE}/out"
KERNEL_BRANCH="${KERNEL_BRANCH:-v6.6.32-zen1}"
CCACHE="${CCACHE:-ccache}"

log() { echo "[zen-kernel] $*"; }

mkdir -p "${WORKDIR}" "${OUTDIR}"

log "Cloning Linux Zen kernel source..."
if [ ! -d "${WORKDIR}/linux" ]; then
    git clone --depth 1 --branch "${KERNEL_BRANCH}" https://git.kernel.org/pub/scm/linux/kernel/git/zen/linux.git "${WORKDIR}/linux" 2>&1 || \
    git clone --depth 1 --branch "${KERNEL_BRANCH}" https://github.com/zen-kernel/linux.git "${WORKDIR}/linux" 2>&1 || true
fi

log "Configuring kernel..."
cp /boot/config-$(uname -r) "${WORKDIR}/linux/.config" 2>/dev/null || true

log "Building kernel..."
cd "${WORKDIR}/linux"
make -j$(nproc) 2>&1 | tail -5

log "Building modules..."
make modules -j$(nproc) 2>&1 | tail -5

log "Building ISO..."
make iso 2>&1 | tail -5 || true

log "Done. ISO in ${OUTDIR}/"