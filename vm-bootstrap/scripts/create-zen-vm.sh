#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail
NAME="${1:-}"
BASE_IMAGE="${VM_BASE_IMAGE:-/var/lib/libvirt/images/zen-base.qcow2}"
DISK_SIZE="${VM_DISK_SIZE:-16G}"
MEMORY="${VM_MEMORY:-4096}"
CPUS="${VM_CPUS:-4}"
DISK_DIR="${VM_DISK_DIR:-/var/lib/libvirt/images/vms}"
DISK_PATH="$DISK_DIR/${NAME}.qcow2"
BRIDGE="${VM_BRIDGE:-virbr0}"
CLOUD_ISO_DIR="${VM_CLOUD_ISO_DIR:-/var/lib/libvirt/images/cloud-isos}"
CLOUD_ISO="$CLOUD_ISO_DIR/${NAME}-cloud-init.iso"

if [ -z "$NAME" ]; then
  echo "Usage: $0 <vm-name>"
  exit 1
fi

mkdir -p "$DISK_DIR" "$CLOUD_ISO_DIR"
if [ ! -f "$BASE_IMAGE" ]; then
  echo "Base image missing: $BASE_IMAGE"
  exit 1
fi

# Create copy-on-write disk from base image
qemu-img create -f qcow2 -b "$BASE_IMAGE" -F qcow2 "$DISK_PATH" "$DISK_SIZE"

# Cloud-init ISO for first-boot setup
cat > "/tmp/${NAME}-user-data.yaml" <<YAML
#cloud-config
hostname: ${NAME}
users:
  - name: sin
    sudo: ALL=(ALL) NOPASSWD:ALL
    shell: /bin/bash
    ssh_authorized_keys:
      - $(test -f ~/.ssh/id_ed25519.pub && cat ~/.ssh/id_ed25519.pub || echo 'REPLACE_WITH_SSH_KEY')
runcmd:
  - [ sed, -i, 's/^#Color/Color/', /etc/pacman.conf ]
  - [ sed, -i, 's/^#ParallelDownloads/ParallelDownloads/', /etc/pacman.conf ]
  - [ pacman, -Syy, --noconfirm ]
  - [ systemctl, enable, sshd ]
YAML

cat > "/tmp/${NAME}-meta-data.yaml" <<YAML
instance-id: ${NAME}
local-hostname: ${NAME}
YAML

cloud-localds "$CLOUD_ISO" "/tmp/${NAME}-user-data.yaml" "/tmp/${NAME}-meta-data.yaml"
rm -f "/tmp/${NAME}-user-data.yaml" "/tmp/${NAME}-meta-data.yaml"

# Define VM with libvirt
sudo virt-install \
  --name "$NAME" \
  --memory "$MEMORY" \
  --vcpus "$CPUS" \
  --disk "$DISK_PATH",format=qcow2,bus=virtio \
  --disk "$CLOUD_ISO",device=cdrom \
  --network network=default,model=virtio \
  --graphics spice \
  --os-variant archlinux \
  --boot hd,cdrom,menu=on \
  --noautoconsole

echo "Created VM: $NAME"
echo "Disk: $DISK_PATH"
echo "Cloud-init ISO: $CLOUD_ISO"
