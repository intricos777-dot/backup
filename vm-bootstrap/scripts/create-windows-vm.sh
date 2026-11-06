#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
NAME="${1:-}"
DISK_SIZE="${VM_DISK_SIZE:-80G}"
MEMORY="${VM_MEMORY:-8192}"
CPUS="${VM_CPUS:-6}"
DISK_DIR="${VM_DISK_DIR:-/home/livings/vms/disks}"
DISK_PATH="$DISK_DIR/${NAME}.qcow2"
ISO_PATH="${WINDOWS_ISO:-}"
BRIDGE="${VM_BRIDGE:-virbr0}"

if [ -z "$NAME" ] || [ -z "$ISO_PATH" ] || [ ! -f "$ISO_PATH" ]; then
  echo "Usage: $0 <vm-name> <windows-iso-path>"
  exit 1
fi

mkdir -p "$DISK_DIR"
qemu-img create -f qcow2 "$DISK_PATH" "$DISK_SIZE"

cat > "/home/livings/vms/${NAME}.xml" <<XML
<domain type='kvm'>
  <name>${NAME}</name>
  <memory unit='MiB'>${MEMORY}</memory>
  <vcpu placement='static'>${CPUS}</vcpu>
  <os>
    <type arch='x86_64' machine='pc'>hvm</type>
    <boot dev='cdrom'/>
    <boot dev='hd'/>
  </os>
  <devices>
    <disk type='file' device='cdrom'>
      <driver name='qemu' type='raw'/>
      <source file='${ISO_PATH}'/>
      <target dev='hdc' bus='ide'/>
      <readonly/>
    </disk>
    <disk type='file' device='disk'>
      <driver name='qemu' type='qcow2'/>
      <source file='${DISK_PATH}'/>
      <target dev='hda' bus='ide'/>
    </disk>
    <interface type='bridge'>
      <source bridge='${BRIDGE}'/>
      <model type='virtio'/>
    </interface>
    <console type='pty'/>
    <input type='tablet' bus='usb'/>
    <graphics type='spice' autoport='yes'/>
  </devices>
</domain>
XML

echo "Created Windows VM: $NAME"
