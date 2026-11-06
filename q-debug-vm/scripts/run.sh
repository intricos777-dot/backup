#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
# Q Debug VM — boot. Requires the disk+seed built first: vm/build.sh
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
IMG="${QDEBUG_IMG:-$HOME/.local/share/qemu/q-debug-vm.img}"
SEED="${QDEBUG_SEED:-$HOME/.local/share/qemu/q-debug-seed.iso}"
mkdir -p "$(dirname "$IMG")"
if [ ! -f "$IMG" ]; then
  echo "[!] no VM disk at $IMG — run vm/build.sh first" >&2
  exit 1
fi
if [ ! -f "$SEED" ]; then
  echo "[!] no seed ISO at $SEED — run vm/build.sh first" >&2
  exit 1
fi
exec qemu-system-x86_64 \
  -enable-kvm -m 4G -smp 2 \
  -drive file="$IMG",format=qcow2,if=virtio \
  -drive file="$SEED",format=raw,if=virtio,media=cdrom \
  -netdev user,id=net,hostfwd=tcp::2222-:22,hostfwd=tcp::8080-:8080 \
  -device virtio-net-pci,netdev=net \
  -virtfs local,path="$REPO_DIR",mount_tag=hostshare,security_model=none,readonly=on \
  -display gtk,show-cursor=on
