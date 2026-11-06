#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
name="zen-suite"
iso_name="zen-suite"
iso_label="ZEN_SUITE_$(date +%Y%m%d)"
iso_publisher="Zen Suite Project"
iso_application="Zen Suite Live/Rescue ISO"
iso_version="$(date +%Y.%m.%d)"
install_dir="arch"
buildmodes=("iso")
bootmodes=('bios.syslinux.mbr' 'bios.syslinux.eltorito' 'uefi.x64.systemd-boot.esp' 'uefi.x64.systemd-boot.eltorito')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_size="8G"
file_permissions=()
