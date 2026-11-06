#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# build-zen-suite-iso.sh - Build a standalone Zen Suite ISO with a compiled kernel
# Usage: sudo ./build-zen-suite-iso.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKDIR="${SCRIPT_DIR}/build/work"
OUTDIR="${SCRIPT_DIR}/build/out"
ISO_DIR="${WORKDIR}/iso"
KERNEL_VERSION="${KERNEL_VERSION:-$(uname -r)}"
ISO_NAME="zen-suite-${KERNEL_VERSION}-$(date +%Y%m%d).iso"

log() { echo "[zen-build] $*"; }

# Check root
if [ "$(id -u)" -ne 0 ]; then
    echo "ERROR: This script must be run as root" >&2
    exit 1
fi

# Dependencies
for cmd in pacstrap mkinitcpio grub-mkrescue xorriso; do
    if ! command -v "$cmd" &>/dev/null; then
        log "Missing: $cmd. Installing..."
        pacman -S --noconfirm "$cmd" 2>/dev/null || true
    fi
done

log "=== Phase 1: Creating chroot with Linux Zen kernel ==="
mkdir -p "${WORKDIR}" "${OUTDIR}" "${ISO_DIR}"

# Create chroot with Zen kernel
if [ ! -d "${WORKDIR}/chroot" ]; then
    log "Running pacstrap (20-40 min)..."
    pacstrap -c "${WORKDIR}/chroot" base linux linux-firmware mkinitcpio grub xorriso dosfstools mtools squashfs-tools 2>&1 | tail -5
fi

log "=== Phase 2: Building initramfs ==="
arch-chroot "${WORKDIR}/chroot" mkinitcpio -P 2>&1 | tail -5 || true

log "=== Phase 3: Copying kernel and initramfs ==="
rm -rf "${ISO_DIR}"
mkdir -p "${ISO_DIR}/boot/grub" "${ISO_DIR}/zen-suite"

cp "${WORKDIR}/chroot/boot/vmlinuz-linux" "${ISO_DIR}/boot/vmlinuz-zen" 2>/dev/null || \
    cp "/boot/vmlinuz-linux-zen" "${ISO_DIR}/boot/vmlinuz-zen"
cp "${WORKDIR}/chroot/boot/initramfs-linux.img" "${ISO_DIR}/boot/initramfs-zen.img" 2>/dev/null || \
    cp "/boot/initramfs-linux-zen.img" "${ISO_DIR}/boot/initramfs-zen.img"
cp "/boot/initramfs-linux-zen-fallback.img" "${ISO_DIR}/boot/initramfs-zen-fallback.img" 2>/dev/null || true

log "=== Phase 4: Installing Zen Suite components ==="
# Copy zen-core tooling
if [ -d "${SCRIPT_DIR}/../zen-suite/zen-core" ]; then
    cp -r "${SCRIPT_DIR}/../zen-suite/zen-core"/* "${ISO_DIR}/zen-suite/" 2>/dev/null || true
fi

# Copy from linux-zen-build if available
if [ -d "/home/livings/Projects/polsia/businesses/linux-zen-build/zen-suite/zen-core" ]; then
    cp -r /home/livings/Projects/polsia/businesses/linux-zen-build/zen-suite/zen-core/* "${ISO_DIR}/zen-suite/" 2>/dev/null || true
fi

log "=== Phase 5: Creating GRUB config ==="
cat > "${ISO_DIR}/boot/grub/grub.cfg" <<'GRUBEOF'
set default=0
set timeout=10

menuentry "Zen Suite - Linux Zen (standalone)" {
    linux /boot/vmlinuz-zen root=/dev/sr0 ro quiet
    initrd /boot/initramfs-zen.img
}

menuentry "Zen Suite - Linux Zen (fallback)" {
    linux /boot/vmlinuz-zen root=/dev/sr0 ro quiet
    initrd /boot/initramfs-zen-fallback.img
}

menuentry "Zen Suite - Rescue Shell" {
    linux /boot/vmlinuz-zen root=/dev/sr0 ro single init=/bin/bash
    initrd /boot/initramfs-zen.img
}
GRUBEOF

log "=== Phase 6: Building ISO ==="
grub-mkrescue "${ISO_DIR}" -o "${OUTDIR}/${ISO_NAME}" 2>&1 | tail -5

log "=== Phase 7: Verifying ==="
if [ -f "${OUTDIR}/${ISO_NAME}" ]; then
    SIZE=$(stat -c%s "${OUTDIR}/${ISO_NAME}")
    log "ISO created: ${OUTDIR}/${ISO_NAME} (${SIZE} bytes)"
    file "${OUTDIR}/${ISO_NAME}"
else
    log "ERROR: ISO not found at ${OUTDIR}/${ISO_NAME}"
    exit 1
fi

log "=== Done ==="
echo "ISO: ${OUTDIR}/${ISO_NAME}"