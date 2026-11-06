#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
# Build the Q Debug VM: OS image + cloud-init seed (portal auto-deployed).
VM_DIR="$(cd "$(dirname "$0")/.." && pwd)"
DATA_DIR="${HOME}/.local/share/qemu"
IMG="${QDEBUG_IMG:-$DATA_DIR/q-debug-vm.img}"
SEED="$DATA_DIR/q-debug-seed.iso"
CLOUD_IMG="$DATA_DIR/ubuntu-24.04-minimal-cloudimg-amd64.img"
URL="https://cloud-images.ubuntu.com/minimal/releases/noble/release/ubuntu-24.04-minimal-cloudimg-amd64.img"

mkdir -p "$DATA_DIR"

if [ ! -f "$CLOUD_IMG" ]; then
  echo "[*] downloading Ubuntu minimal cloud image..."
  curl -L --fail --retry 3 -o "$CLOUD_IMG" "$URL"
fi

if [ ! -f "$IMG" ]; then
  echo "[*] creating VM disk from cloud image..."
  qemu-img create -f qcow2 -F qcow2 -b "$CLOUD_IMG" "$IMG" 20G
  qemu-img resize "$IMG" 20G
fi

echo "[*] building cloud-init seed..."
cloud-localds "$SEED" "$VM_DIR/vm/user-data" "$VM_DIR/vm/meta-data"

echo "[*] done:"
echo "    disk  $IMG"
echo "    seed  $SEED"
echo "    boot: scripts/run.sh  (portal at http://localhost:8080, ssh -p 2222 quser@localhost)"
