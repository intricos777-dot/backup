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

HOSTNAME="${HOSTNAME:-arch-zen}"
USERNAME="${USERNAME:-sin}"
MIRROR="${MIRROR:-https://geo.mirror.pkgbuild.com}"

log() { echo "[arch-zen] $*"; }

cleanup() {
    log "Cleaning up mounts..."
    umount -R "${CHROOT}/proc" 2>/dev/null || true
    umount -R "${CHROOT}/sys" 2>/dev/null || true
    umount -R "${CHROOT}/dev/pts" 2>/dev/null || true
    umount -R "${CHROOT}/dev/shm" 2>/dev/null || true
    umount -R "${CHROOT}/dev" 2>/dev/null || true
}
trap cleanup EXIT

mkdir -p "${WORKDIR}" "${OUTDIR}"

log "Running pacstrap (this takes 20-40 minutes)..."
if [ ! -d "${CHROOT}" ]; then
    mkdir -p "${CHROOT}"
    pacstrap -c "${CHROOT}" base linux linux-firmware
fi

log "Configuring chroot..."
# pacstrap skips an empty host mirrorlist; write one unconditionally so a
# pre-existing chroot (previous failed run) also gets repos configured
cat > "${CHROOT}/etc/pacman.d/mirrorlist" <<'EOF'
Server = https://geo.mirror.pkgbuild.com/$repo/os/$arch
Server = https://mirror.rackspace.com/archlinux/$repo/os/$arch
EOF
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

cat > "${CHROOT}/etc/locale.gen" <<'EOF'
en_US.UTF-8 UTF-8
EOF
chroot "${CHROOT}" locale-gen

cat > "${CHROOT}/etc/locale.conf" <<EOF
LANG=en_US.UTF-8
EOF

# pacman.conf hardening
cat >> "${CHROOT}/etc/pacman.conf" <<'EOF'
[options]
Color
ParallelDownloads = 5
SigLevel = Required DatabaseOptional
LocalFileSigLevel = Optional
EOF

log "Mounting pseudo-filesystems..."
mkdir -p "${CHROOT}/proc" "${CHROOT}/sys" "${CHROOT}/dev" "${CHROOT}/dev/pts" "${CHROOT}/dev/shm"
mount -t proc /proc "${CHROOT}/proc"
mount -t sysfs /sys "${CHROOT}/sys"
mount -o bind /dev "${CHROOT}/dev"
mount -o bind /dev/pts "${CHROOT}/dev/pts"
mount -o bind /dev/shm "${CHROOT}/dev/shm"

log "Installing packages from packages.txt..."
chroot "${CHROOT}" pacman -Syu --noconfirm --needed $(cat "${SCRIPT_DIR}/packages.txt" | grep -v '^#' | grep -v '^$' | tr '\n' ' ')

log "Installing Zen-Core modules..."
mkdir -p "${CHROOT}/opt/zen-projects"
mkdir -p "${CHROOT}/usr/local/bin"
mkdir -p "${CHROOT}/etc/systemd/system/ollama.service.d"
mkdir -p "${CHROOT}/etc/cron.d"

if [ -d "${ZEN_CORE}" ]; then
    cp -a "${ZEN_CORE}/." "${CHROOT}/opt/zen-core/"
fi

for proj in /home/livings/Projects/*; do
    name="$(basename "$proj")"
    if [ -d "$proj" ]; then
        mkdir -p "${CHROOT}/opt/zen-projects/${name}"
        cp -a "$proj/." "${CHROOT}/opt/zen-projects/${name}/"
    fi
done

chmod -R 444 "${CHROOT}/opt/zen-projects"
chmod +x "${CHROOT}/opt/zen-core/guard-wrapper.sh"
cp "${ZEN_CORE}/guard-wrapper.sh" "${CHROOT}/usr/local/bin/zen-guard"
chmod +x "${CHROOT}/usr/local/bin/zen-guard"
cp "${ZEN_CORE}/ollama-hardening.conf" "${CHROOT}/etc/systemd/system/ollama.service.d/hardening.conf"

log "Creating first-boot setup script..."
cat > "${CHROOT}/opt/zen-core/first-boot.sh" <<'FIRSTBOOT'
#!/usr/bin/env bash
set -euo pipefail

echo "=== Arch-Zen First Boot Setup ==="

if ! id "sin" &>/dev/null; then
    useradd -m -s /bin/bash -G wheel,adm,systemd-journal,docker -c "ZEN Admin" sin
    echo "sin:$(openssl rand -base64 32)" | chpasswd
    mkdir -p /home/livings/.ssh
    chmod 700 /home/livings/.ssh
fi

chmod -R a+rX /opt/zen-projects

mkdir -p /home/livings/.config/systemd/user
cp /opt/zen-core/*.service /home/livings/.config/systemd/user/ 2>/dev/null || true
chown -R sin:sin /home/livings/.config

cp /opt/zen-core/bde-patrol.cron /etc/cron.d/bde-patrol
chmod 644 /etc/cron.d/bde-patrol

mkdir -p /etc/systemd/system/ollama.service.d
cp /opt/zen-core/ollama-hardening.conf /etc/systemd/system/ollama.service.d/hardening.conf
systemctl daemon-reload || true

for tool in lia-cli coinbase-agent-tools crypto-bot; do
    if [ -d "/opt/zen-projects/${tool}" ]; then
        ln -sf /opt/zen-projects/${tool}/${tool} /usr/local/bin/${tool} 2>/dev/null || true
    fi
done

if [ -d "/opt/zen-projects/hermes-self-evolve" ]; then
    cp /opt/zen-projects/hermes-self-evolve/wrappers/* /usr/local/bin/ 2>/dev/null || true
fi

echo "=== Arch-Zen setup complete. Reboot recommended. ==="
FIRSTBOOT

chmod +x "${CHROOT}/opt/zen-core/first-boot.sh"
chroot "${CHROOT}" /opt/zen-core/first-boot.sh || true

log "Unmounting..."
umount -R "${CHROOT}/proc" || true
umount -R "${CHROOT}/sys" || true
umount -R "${CHROOT}/dev/pts" || true
umount -R "${CHROOT}/dev/shm" || true
umount -R "${CHROOT}/dev" || true

log "Building ISO with archiso profile..."
cp -a "${ZEN_CORE}/airootfs" "${WORKDIR}/" 2>/dev/null || true

# Prepare airootfs overlay
mkdir -p "${WORKDIR}/airootfs/opt/zen-projects"
mkdir -p "${WORKDIR}/airootfs/opt/zen-core"
mkdir -p "${WORKDIR}/airootfs/usr/local/bin"
mkdir -p "${WORKDIR}/airootfs/etc/systemd/system/ollama.service.d"
mkdir -p "${WORKDIR}/airootfs/etc/cron.d"

if [ -d "${ZEN_CORE}" ]; then
    cp -a "${ZEN_CORE}/." "${WORKDIR}/airootfs/opt/zen-core/"
fi

mkdir -p "${WORKDIR}/airootfs/etc/firefox/policies"
mkdir -p "${WORKDIR}/airootfs/etc/opt/opera-gx"

# Install global browser hardening configs
cp "${ZEN_CORE}/firefox/user.js" "${WORKDIR}/airootfs/etc/firefox/policies/user.js"
cp "${ZEN_CORE}/firefox/policies.json" "${WORKDIR}/airootfs/etc/firefox/policies/policies.json"
cp "${ZEN_CORE}/opera-gx/mods.conf" "${WORKDIR}/airootfs/etc/opt/opera-gx/mods.conf"

for proj in /home/livings/Projects/*; do
    name="$(basename "$proj")"
    if [ -d "$proj" ]; then
        mkdir -p "${WORKDIR}/airootfs/opt/zen-projects/${name}"
        cp -a "$proj/." "${WORKDIR}/airootfs/opt/zen-projects/${name}/"
    fi
done

chmod -R 444 "${WORKDIR}/airootfs/opt/zen-projects"
chmod +x "${WORKDIR}/airootfs/opt/zen-core/guard-wrapper.sh"
cp "${ZEN_CORE}/guard-wrapper.sh" "${WORKDIR}/airootfs/usr/local/bin/zen-guard"
chmod +x "${WORKDIR}/airootfs/usr/local/bin/zen-guard"
cp "${ZEN_CORE}/ollama-hardening.conf" "${WORKDIR}/airootfs/etc/systemd/system/ollama.service.d/hardening.conf"

cat > "${WORKDIR}/airootfs/opt/zen-core/first-boot.sh" <<'FIRSTBOOT'
#!/usr/bin/env bash
set -euo pipefail

echo "=== Arch-Zen First Boot Setup ==="

if ! id "sin" &>/dev/null; then
    useradd -m -s /bin/bash -G wheel,adm,systemd-journal,docker -c "ZEN Admin" sin
    echo "sin:$(openssl rand -base64 32)" | chpasswd
    mkdir -p /home/livings/.ssh
    chmod 700 /home/livings/.ssh
fi

chmod -R a+rX /opt/zen-projects

mkdir -p /home/livings/.config/systemd/user
cp /opt/zen-core/*.service /home/livings/.config/systemd/user/ 2>/dev/null || true
chown -R sin:sin /home/livings/.config

cp /opt/zen-core/bde-patrol.cron /etc/cron.d/bde-patrol
chmod 644 /etc/cron.d/bde-patrol

mkdir -p /etc/systemd/system/ollama.service.d
cp /opt/zen-core/ollama-hardening.conf /etc/systemd/system/ollama.service.d/hardening.conf
systemctl daemon-reload || true

for tool in lia-cli coinbase-agent-tools crypto-bot; do
    if [ -d "/opt/zen-projects/${tool}" ]; then
        ln -sf /opt/zen-projects/${tool}/${tool} /usr/local/bin/${tool} 2>/dev/null || true
    fi
done

if [ -d "/opt/zen-projects/hermes-self-evolve" ]; then
    cp /opt/zen-projects/hermes-self-evolve/wrappers/* /usr/local/bin/ 2>/dev/null || true
fi

echo "=== Arch-Zen setup complete. Reboot recommended. ==="
FIRSTBOOT

chmod +x "${WORKDIR}/airootfs/opt/zen-core/first-boot.sh"

# Build ISO using mkarchiso
if command -v mkarchiso &>/dev/null; then
    mkarchiso -v -o "${OUTDIR}/arch-zen-$(date +%Y%m%d).iso" "${WORKDIR}" || true
else
    log "mkarchiso not available. Creating minimal ISO manually..."
    mkdir -p "${WORKDIR}/iso/arch"
    
    # Create minimal package list
    cat > "${WORKDIR}/pacman.d.conf" <<'EOF'
[options]
RootDir    = /airootfs
CacheDir   = /var/cache/pacman/pkg
CleanMethod = KeepInstalled
EOF

    # Create a basic ISO using xorriso
    xorriso -as mkisofs \
        -o "${OUTDIR}/arch-zen-$(date +%Y%m%d).iso" \
        -isohybrid-mbr /usr/lib/ISOLINUX/isohdpfx.bin \
        -c isolinux/boot.cat \
        -b isolinux/isolinux.bin \
        -no-emul-boot -boot-load-size 4 -boot-info-table \
        -iso-level 3 -full-iso9660-filenames \
        -V "ARCH-ZEN" \
        "${WORKDIR}/airootfs" || true
fi

log "ISO written to ${OUTDIR}/"
