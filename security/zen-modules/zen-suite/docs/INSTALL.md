<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Zen Suite Installation Guide

> **Applies to:** `kali-zen` and `arch-zen`  
> **Version:** 1.0.0  
> **Last Updated:** 2026-08-09

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Preparing Installation Media](#preparing-installation-media)
3. [kali-zen Installation](#kali-zen-installation)
4. [arch-zen Installation](#arch-zen-installation)
5. [Post-Installation Configuration](#post-installation-configuration)
6. [First Boot & Verification](#first-boot--verification)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | x86_64 with VT-x/AMD-V | 8+ cores, AES-NI support |
| RAM | 4 GB | 16 GB+ (32 GB for AI workloads) |
| Storage | 40 GB | 100 GB NVMe SSD |
| GPU | Integrated | NVIDIA RTX 3060+ or AMD RX 6700 XT+ (for Ollama acceleration) |
| TPM | Optional (TPM 2.0 recommended for disk encryption) | TPM 2.0 + SecureBoot |
| Network | Ethernet or Wi-Fi | 1 Gbps+ |
| Display | 1280x720 | 1920x1080+ |

### Software Prerequisites

- **BIOS/UEFI:** UEFI 2.5+ recommended (Legacy BIOS supported)
- **Secure Boot:** Optional but recommended (see [Secure Boot Setup](#secure-boot-setup))
- **Virtualization:** For VM installs, use QEMU/KVM, VirtualBox, or VMware with UEFI support

---

## Preparing Installation Media

### Option A: Create Bootable USB (Linux)

```bash
# Download the ISO
wget https://github.com/intricos777-dot/zen-suite/releases/download/v1.0.0/arch-zen-1.0.0-x86_64.iso
wget https://github.com/intricos777-dot/zen-suite/releases/download/v1.0.0/arch-zen-1.0.0-x86_64.iso.sha256sum

# Verify checksum
sha256sum -c arch-zen-1.0.0-x86_64.iso.sha256sum

# Write to USB (replace /dev/sdX with your USB device)
sudo dd if=arch-zen-1.0.0-x86_64.iso of=/dev/sdX bs=4M status=progress oflag=sync
sync
```

### Option B: Create Bootable USB (Windows)

Use [Rufus](https://rufus.ie) or [balenaEtcher](https://www.balena.io/etcher/):
1. Select the downloaded ISO
2. Select target USB drive (8 GB+)
3. Select "GPT partition scheme for UEFI"
4. Click "Start" and wait for completion

### Option C: Virtual Machine Installation

#### QEMU/KVM

```bash
# Create disk image
qemu-img create -f qcow2 zen-vm.qcow2 40G

# Boot installer
qemu-system-x86_64 \
  -enable-kvm \
  -cpu host \
  -m 4096 \
  -drive file=zen-vm.qcow2,format=qcow2 \
  -cdrom arch-zen-1.0.0-x86_64.iso \
  -boot d \
  -netdev user,id=net0 \
  -device e1000,netdev=net0 \
  -display gtk,gl=on
```

#### VMware Workstation / Fusion

1. Create a new VM → "Linux" → "Other Linux 5.x 64-bit"
2. Set firmware to "UEFI"
3. Attach ISO to CD/DVD drive
4. Allocate 4 GB+ RAM and 40 GB+ disk
5. Enable 3D acceleration

#### VirtualBox

```bash
# Create VM
VBoxManage createvm --name zen-suite --register
VBoxManage modifyvm zen-suite --cpus 4 --memory 4096 --vram 128
VBoxManage modifyvm zen-suite --firmware efi --boot1 dvd --boot2 disk
VBoxManage createhd --filename ~/VirtualBox\ VMs/zen-suite/zen-suite.vdi --size 40000
VBoxManage storagectl zen-suite --name "SATA Controller" --add sata
VBoxManage storageattach zen-suite --storagectl "SATA Controller" --port 0 --device 0 \
  --type hdd --medium ~/VirtualBox\ VMs/zen-suite/zen-suite.vdi
VBoxManage storagectl zen-suite --name "IDE Controller" --add ide
VBoxManage storageattach zen-suite --storagectl "IDE Controller" --port 0 --device 0 \
  --type dvddrive --medium arch-zen-1.0.0-x86_64.iso
```

---

## kali-zen Installation

### Step 1: Boot the Installer

1. Insert the bootable USB or mount the ISO in your VM
2. Reboot and enter boot menu (F12, F10, or Del depending on system)
3. Select the Zen Suite boot entry
4. At the GRUB menu, choose "Kali Zen Installer (Graphical)" or "Kali Zen Installer (Text)"

### Step 2: Language & Region

1. Select your preferred language
2. Select your keyboard layout
3. Select your time zone

### Step 3: Disk Encryption & Partitioning

**Recommended: Full Disk Encryption with TPM2**

1. Select "Guided - Use entire disk with LUKS + TPM2"
2. Confirm disk selection
3. Choose LUKS2 encryption
4. Set a strong passphrase (minimum 12 characters, recommended 20+)
5. Select TPM2 PCR policy: **PCR 0, 2, 4, 7** (boot firmware, option ROM, boot loader, secure boot state)
6. Confirm partitioning scheme

**Alternative: Standard LUKS Encryption**

If TPM2 is not available:
1. Select "Guided - Use entire disk with LUKS"
2. Set a strong passphrase
3. Proceed without TPM2 binding

**Alternative: No Encryption**

For air-gapped lab environments:
1. Select "Guided - Use entire disk"
2. No encryption (not recommended for production use)

### Step 4: User Account Setup

1. Set your full name
2. Set your username
3. Set a strong password (minimum 16 characters recommended)
4. Confirm password

### Step 5: Base System Installation

1. Confirm mirror selection (default Kali mirrors are pre-configured)
2. Select "Install GRUB bootloader" → `/dev/sda` (or your disk)
3. If using Secure Boot, GRUB will enroll automatically

### Step 6: Zen Suite Customization

During the "Software selection" phase:

1. **Select all Zen Suite profiles:**
   - [x] Kali Zen Complete Suite
   - [x] AI Development Tools
   - [x] Cryptocurrency Tools
   - [x] BDE & Security Hardening
   - [x] Forensic Toolkit
   - [x] Wireless Testing Toolkit

2. **Additional options:**
   - [ ] Docker (recommended for containerized workloads)
   - [x] GNOME Desktop Environment
   - [x] Signal Desktop
   - [x] VeraCrypt

3. Review selections and click "Install"

### Step 7: Finalize Installation

1. Wait for package installation (~20-45 minutes depending on hardware)
2. Set GRUB password (optional but recommended)
3. Reboot and remove USB/ISO

---

## arch-zen Installation

### Step 1: Boot the Installer

1. Boot from the USB or ISO
2. At the boot menu, select "Arch Zen Installer"

### Step 2: Keyboard & Console

```bash
# Load keymap (if non-US)
loadkeys us

# Verify boot mode
cat /sys/firmware/efi/efivars || echo "Legacy BIOS mode"
```

### Step 3: Network Configuration

```bash
# Wi-Fi
iwctl
[iwd]# device list
[iwd]# station wlan0 scan
[iwd]# station wlan0 get-networks
[iwd]# station wlan0 connect SSID_NAME
[iwd]# exit

# Verify connectivity
ping archlinux.org
```

### Step 4: Disk Partitioning & Encryption

**Recommended: LUKS2 + TPM2**

```bash
# List disks
lsblk

# Example disk: /dev/nvme0n1

# Partition (UEFI)
parted /dev/nvme0n1 -- mklabel gpt
parted /dev/nvme0n1 -- mkpart ESP 1MiB 512MiB
parted /dev/nvme0n1 -- mkpart primary 512MiB 100%
parted /dev/nvme0n1 -- set 1 esp on

# Format EFI
mkfs.fat -F32 /dev/nvme0n1p1

# Setup LUKS2
cryptsetup luksFormat --type luks2 --pbkdf argon2id /dev/nvme0n1p2
cryptsetup open /dev/nvme0n1p2 cryptroot

# Create Btrfs subvolumes
mkfs.btrfs /dev/mapper/cryptroot
mount /dev/mapper/cryptroot /mnt
btrfs subvolume create /mnt/@
btrfs subvolume create /mnt/@home
btrfs subvolume create /mnt/@var
btrfs subvolume create /mnt/@snapshots
umount /mnt

# Mount subvolumes
mount -o subvol=@,compress=zstd:1 /dev/mapper/cryptroot /mnt
mkdir -p /mnt/{home,var,.snapshots,boot}
mount -o subvol=@home /dev/mapper/cryptroot /mnt/home
mount -o subvol=@var /dev/mapper/cryptroot /mnt/var
mount -o subvol=@snapshots /dev/mapper/cryptroot /mnt/.snapshots
mount /dev/nvme0n1p1 /mnt/boot

# Generate keyfile for TPM2
cryptsetup luksAddKey --key-file /root/install.key /dev/nvme0n1p2

# Generate initramfs keyfile
dd if=/dev/urandom of=/root/install.key bs=64 count=1
chmod 000 /root/install.key
```

### Step 5: Install Base System

```bash
# Install essential packages
pacstrap /mnt base base-devel linux-zen linux-zen-headers \
  zsh starship git curl wget jq vim neovim htop btop \
  networkmanager openssh grub efibootmgr

# Generate fstab
genfstab -U /mnt >> /mnt/etc/fstab

# Chroot
arch-chroot /mnt
```

### Step 6: System Configuration

```bash
# Timezone
ln -sf /usr/share/zoneinfo/UTC /etc/localtime
hwclock --systohc

# Locale
echo "en_US.UTF-8 UTF-8" >> /etc/locale.gen
locale-gen
echo "LANG=en_US.UTF-8" > /etc/locale.conf

# Hostname
echo "zen-workstation" > /etc/hostname

# Root password
passwd

# User creation
useradd -m -G wheel,storage,power -s /bin/zsh zen
passwd zen
echo "zen ALL=(ALL) ALL" > /etc/sudoers.d/zen

# Bootloader
grub-install --target=x86_64-efi --efi-directory=/boot --bootloader-id=ZEN
grub-mkconfig -o /boot/grub/grub.cfg

# Enable services
systemctl enable NetworkManager
systemctl enable sshd

# Exit chroot
exit
```

### Step 7: Zen Suite Post-Install

```bash
# Reboot into installed system
reboot

# Clone Zen Suite repository
sudo pacman -S git
git clone https://github.com/intricos777-dot/zen-suite.git ~/zen-suite
cd ~/zen-suite

# Install Zen Suite meta-package
sudo ./install-zen.sh --components all
```

---

## Post-Installation Configuration

### Secure Boot Setup

#### Enrolling Secure Boot Keys (Optional but Recommended)

```bash
# Install sbctl
sudo pacman -S sbctl  # arch-zen
sudo apt install sbctl  # kali-zen

# Create keys
sudo sbctl create-keys

# Enroll keys
sudo sbctl enroll-keys

# Sign bootloader and kernel
sudo sbctl sign -s /boot/EFI/ZEN/grubx64.efi
sudo sbctl sign -s /boot/vmlinuz-linux-zen

# Verify Secure Boot status
sudo sbctl status
```

### TPM2 Disk Unlock Configuration

```bash
# Verify TPM2 is present
systemd-cryptenroll --tpm2-device=list

# Enroll TPM2 for root partition
sudo systemd-cryptenroll --tpm2-device=auto --tpm2-pcrs=0+2+4+7 /dev/nvme0n1p2

# Test TPM2 unlock (reboot without passphrase)
sudo systemctl reboot
```

### Ollama Configuration

```bash
# Verify Ollama service
systemctl status ollama

# Pull default models
ollama pull llama3.1:8b
ollama pull mistral:7b
ollama pull codellama:7b

# Test inference
ollama run llama3.1:8b "Hello from Zen Suite"
```

### BDE Patrol Initialization

```bash
# Initialize BDE patrol
sudo bde-patrol init

# Run initial patrol
sudo bde-patrol run --full

# Verify patrol logs
journalctl -u bde-patrol --since today
```

### Signal Guard Setup

```bash
# Enable and start signal-guard daemon
sudo systemctl enable --now signal-guard

# Verify guard status
sudo signal-guard status

# Review signal journal
sudo signal-guard journal --tail 50
```

### Hermes Self-Evolve Setup

```bash
# Initialize evolution config
hermes-self-evolve init --profile zen-suite

# Enable autonomous mode (requires review)
hermes-self-evolve enable --autonomous --cron

# Verify status
hermes-self-evolve status
```

---

## First Boot & Verification

### Boot Verification Checklist

- [ ] System boots without errors
- [ ] GRUB menu displays "Zen Suite" entries
- [ ] Disk is automatically unlocked (if TPM2 configured)
- [ ] Network connectivity is established
- [ ] Display manager starts (GDM3/SDDM)

### Post-Boot Verification

```bash
# Run Zen Suite verification
zen-verify --full

# Expected output:
# ✓ Kernel hardening checks passed
# ✓ Compiler hardening flags verified
# ✓ AppArmor/SELinux policies loaded
# ✓ BDE patrol framework active
# ✓ Signal guard daemon running
# ✓ Ollama service healthy
# ✓ TPM2 device enrolled
# ✓ SecureBoot status: enabled
# ✓ All components hardened
```

### System Information

```bash
# View Zen Suite banner
cat /etc/zen-release

# Check kernel version
uname -r

# Check installed packages count
pacman -Q | wc -l  # arch-zen
dpkg -l | wc -l    # kali-zen

# View security status
zen-security status
```

---

## Troubleshooting

### Boot Issues

**Problem:** System fails to boot, drops to GRUB rescue  
**Solution:**
```bash
# Find GRUB installation
set root=(hd0,gpt1)
set prefix=(hd0,gpt1)/EFI/ZEN
insmod normal
normal
```

**Problem:** TPM2 unlock fails  
**Solution:**
```bash
# Boot with fallback passphrase
# Then re-enroll TPM2
sudo systemd-cryptenroll --tpm2-device=auto --tpm2-pcrs=0+2+4+7 /dev/nvme0n1p2
```

### Installation Issues

**Problem:** Network not detected during installation  
**Solution:**
```bash
# Load kernel modules
modprobe e1000e  # Intel wired
modprobe ath9k   # Atheros wireless
ip link set wlan0 up
```

**Problem:** Secure Boot prevents boot  
**Solution:**
- Enter BIOS setup and disable Secure Boot
- Or enroll your own Machine Owner Key (MOK) using `mokutil`

### Post-Install Issues

**Problem:** Ollama GPU acceleration not working  
**Solution:**
```bash
# Install GPU drivers
# NVIDIA
sudo pacman -S nvidia nvidia-utils nvidia-zen
# AMD
sudo pacman -S mesa mesa-amber

# Verify GPU detection
ollama ps
nvidia-smi  # NVIDIA only
```

**Problem:** BDE patrol reports false positives  
**Solution:**
```bash
# Update patrol signatures
sudo bde-patrol update --signatures

# Add exclusion
sudo bde-patrol exclude /path/to/excluded/directory
```

**Problem:** Hermes self-evolve stuck in loop  
**Solution:**
```bash
# Pause evolution
hermes-self-evolve pause

# Reset to last known good state
hermes-self-evolve rollback

# Review evolution log
hermes-self-evolve log --tail 100
```

---

## Additional Resources

- **Official Documentation:** https://intricos777-dot.github.io/zen-suite/
- **GitHub Repository:** https://github.com/intricos777-dot/zen-suite
- **Issue Tracker:** https://github.com/intricos777-dot/zen-suite/issues
- **Discussions:** https://github.com/intricos777-dot/zen-suite/discussions
- **Security Contact:** security@zen-suite.local

---

*End of Installation Guide*
