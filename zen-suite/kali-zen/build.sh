#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ZEN_CORE="${SCRIPT_DIR}/../zen-core"
WORKDIR="${SCRIPT_DIR}/work"
OUTDIR="${SCRIPT_DIR}/out"
CHROOT="${WORKDIR}/chroot"
MOUNT="${WORKDIR}/mnt"

KALI_MIRROR="${KALI_MIRROR:-http://http.kali.org/kali}"
KALI_DIST="${KALI_DIST:-kali-rolling}"
HOSTNAME="${HOSTNAME:-kali-zen}"
USERNAME="${USERNAME:-sin}"

log() { echo "[kali-zen] $*"; }

cleanup() {
    log "Cleaning up mounts..."
    umount -R "${MOUNT}" 2>/dev/null || true
    umount -R "${CHROOT}" 2>/dev/null || true
    losetup -D 2>/dev/null || true
}
trap cleanup EXIT

mkdir -p "${WORKDIR}" "${OUTDIR}"

log "Running debootstrap (this takes 15-30 minutes)..."
if [ ! -d "${CHROOT}" ]; then
    debootstrap --variant=minbase --include=systemd,systemd-sysv "${KALI_DIST}" "${CHROOT}" "${KALI_MIRROR}"
fi

log "Configuring chroot..."
# Fresh Kali archive keyring (debootstrap ships a stale one)
mkdir -p "${CHROOT}/etc/apt/trusted.gpg.d" "${CHROOT}/usr/share/keyrings"
cp /etc/apt/trusted.gpg.d/kali-archive-keyring.gpg "${CHROOT}/etc/apt/trusted.gpg.d/" 2>/dev/null || true
cp /usr/share/keyrings/kali-archive-keyring.gpg "${CHROOT}/usr/share/keyrings/" 2>/dev/null || true
cat > "${CHROOT}/etc/hostname" <<EOF
${HOSTNAME}
EOF

cat > "${CHROOT}/etc/hosts" <<EOF
127.0.0.1       localhost
127.0.1.1       ${HOSTNAME}
::1             localhost ip6-localhost ip6-loopback
ff02::1         ip6-allnodes
ff02::2         ip6-allrouters
EOF

cat > "${CHROOT}/etc/apt/sources.list" <<EOF
deb ${KALI_MIRROR} ${KALI_DIST} main contrib non-free non-free-firmware
deb-src ${KALI_MIRROR} ${KALI_DIST} main contrib non-free non-free-firmware
EOF

log "Mounting pseudo-filesystems..."
mkdir -p "${MOUNT}"
mount -t proc /proc "${CHROOT}/proc"
mount -t sysfs /sys "${CHROOT}/sys"
mount -o bind /dev "${CHROOT}/dev"
mount -o bind /dev/pts "${CHROOT}/dev/pts"

log "Installing packages from packages.txt..."
if [ -f "${SCRIPT_DIR}/packages.txt" ]; then
    chroot "${CHROOT}" apt-get update
    chroot "${CHROOT}" apt-get install -y $(cat "${SCRIPT_DIR}/packages.txt" | grep -v '^#' | grep -v '^$' | tr '\n' ' ')
fi

log "Installing Zen-Core modules..."
mkdir -p "${CHROOT}/opt/zen-projects"
mkdir -p "${CHROOT}/usr/local/bin"
mkdir -p "${CHROOT}/etc/systemd/system/ollama.service.d"
mkdir -p "${CHROOT}/etc/systemd/system/bde-patrol.service.d"
mkdir -p "${CHROOT}/etc/cron.d"

# Copy zen-core
if [ -d "${ZEN_CORE}" ]; then
    cp -a "${ZEN_CORE}/." "${CHROOT}/opt/zen-core/"
mkdir -p "${CHROOT}/etc/firefox/policies"
mkdir -p "${CHROOT}/etc/opt/opera-gx"

# Install global browser hardening configs
cp "${ZEN_CORE}/firefox/user.js" "${CHROOT}/etc/firefox/policies/user.js"
cp "${ZEN_CORE}/firefox/policies.json" "${CHROOT}/etc/firefox/policies/policies.json"
cp "${ZEN_CORE}/opera-gx/mods.conf" "${CHROOT}/etc/opt/opera-gx/mods.conf"

fi

# Copy local projects
for proj in /home/livings/Projects/*; do
    name="$(basename "$proj")"
    if [ -d "$proj" ]; then
        mkdir -p "${CHROOT}/opt/zen-projects/${name}"
        cp -a "$proj/." "${CHROOT}/opt/zen-projects/${name}/"
    fi
done

# Set permissions read-only
chmod -R 444 "${CHROOT}/opt/zen-projects"
chmod +x "${CHROOT}/opt/zen-core/guard-wrapper.sh"

log "Installing Hermes secure wrappers..."
cp "${ZEN_CORE}/guard-wrapper.sh" "${CHROOT}/usr/local/bin/zen-guard"
chmod +x "${CHROOT}/usr/local/bin/zen-guard"

log "Configuring hardened ollama service drop-in..."
cp "${ZEN_CORE}/ollama-hardening.conf" "${CHROOT}/etc/systemd/system/ollama.service.d/hardening.conf"

log "Creating first-boot setup script..."
cat > "${CHROOT}/opt/zen-core/first-boot.sh" <<'FIRSTBOOT'
#!/usr/bin/env bash
set -euo pipefail

echo "=== Kali-Zen First Boot Setup ==="

# 1) Create sin user with secure defaults
if ! id "sin" &>/dev/null; then
    useradd -m -s /bin/bash -G sudo,docker,adm -c "ZEN Admin" sin
    echo "sin:$(openssl rand -base64 32)" | chpasswd
    mkdir -p /home/livings/.ssh
    chmod 700 /home/livings/.ssh
fi

# 2) Copy project repos to /opt/zen-projects (already read-only)
chmod -R a+rX /opt/zen-projects

# 3) Install all systemd user units
mkdir -p /home/livings/.config/systemd/user
cp /opt/zen-core/*.service /home/livings/.config/systemd/user/ 2>/dev/null || true
chown -R sin:sin /home/livings/.config

# 4) Enable BDE patrol cron jobs (system-wide)
cp /opt/zen-core/bde-patrol.cron /etc/cron.d/bde-patrol
chmod 644 /etc/cron.d/bde-patrol

# 5) Configure ollama loopback + origin restriction
mkdir -p /etc/systemd/system/ollama.service.d
cp /opt/zen-core/ollama-hardening.conf /etc/systemd/system/ollama.service.d/hardening.conf
systemctl daemon-reload || true

# 6) Install lia-cli, coinbase-agent-tools, crypto-bot
for tool in lia-cli coinbase-agent-tools crypto-bot; do
    if [ -d "/opt/zen-projects/${tool}" ]; then
        ln -sf /opt/zen-projects/${tool}/${tool} /usr/local/bin/${tool} 2>/dev/null || true
    fi
done

# 7) Setup hermes-agent with secure wrappers
if [ -d "/opt/zen-projects/hermes-self-evolve" ]; then
    cp /opt/zen-projects/hermes-self-evolve/wrappers/* /usr/local/bin/ 2>/dev/null || true
fi

echo "=== Kali-Zen setup complete. Reboot recommended. ==="
FIRSTBOOT

chmod +x "${CHROOT}/opt/zen-core/first-boot.sh"
chroot "${CHROOT}" /opt/zen-core/first-boot.sh || true

log "Unmounting..."
umount -R "${CHROOT}/proc" || true
umount -R "${CHROOT}/sys" || true
umount -R "${CHROOT}/dev/pts" || true
umount -R "${CHROOT}/dev" || true

log "Building ISO filesystem..."
mkdir -p "${WORKDIR}/iso/live"
mkdir -p "${WORKDIR}/iso/isolinux"
mkdir -p "${WORKDIR}/iso/."

# Create minimal squashfs
mksquashfs "${CHROOT}" "${WORKDIR}/iso/live/filesystem.squashfs" -e boot -noappend -comp xz

# Copy kernel + initrd (if present in chroot)
if [ -f "${CHROOT}/boot/vmlinuz-*" ]; then
    vmlinuz="$(ls -t ${CHROOT}/boot/vmlinuz-* | head -1)"
    initrd="$(ls -t ${CHROOT}/boot/initrd.img-* | head -1)"
    cp "${vmlinuz}" "${WORKDIR}/iso/isolinux/vmlinuz"
    cp "${initrd}" "${WORKDIR}/iso/isolinux/initrd"
fi

cat > "${WORKDIR}/iso/isolinux/isolinux.cfg" <<'EOF'
UI menu.c32
PROMPT 0
TIMEOUT 50

MENU TITLE Kali-Zen Hardened Distribution
LABEL live
  MENU LABEL Start Kali-Zen
  KERNEL /isolinux/vmlinuz
  APPEND initrd=/isolinux/initrd boot=live components username=sin hostname=kali-zen quiet splash ---
EOF

cat > "${WORKDIR}/iso/md5sum.txt" <<'EOF'
TBD
EOF

genisoimage -o "${OUTDIR}/kali-zen-$(date +%Y%m%d).iso" \
    -b isolinux/isolinux.bin -c isolinux/boot.cat -no-emul-boot \
    -boot-load-size 4 -boot-info-table -isohybrid-gpt-basdat \
    -joliet -rock "${WORKDIR}/iso"

log "ISO written to ${OUTDIR}/"
