<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Zen Suite FAQ

> **Version:** 1.0.0  
> **Last Updated:** 2026-08-09

---

## Table of Contents

1. [General Questions](#general-questions)
2. [Installation & Setup](#installation--setup)
3. [Security & Hardening](#security--hardening)
4. [BDE Patrol & Integrity](#bde-patrol--integrity)
5. [AI & Ollama](#ai--ollama)
6. [Cryptocurrency Tools](#cryptocurrency-tools)
7. [Hermes Agent](#hermes-agent)
8. [Troubleshooting](#troubleshooting)

---

## General Questions

### What is the Zen Suite?

The Zen Suite is a hardened Linux distribution based on Kali Linux Rolling (`kali-zen`) and Arch Linux (`arch-zen`) with the Zen kernel. It integrates security research tools, AI frameworks, cryptocurrency workflows, and autonomous self-evolution capabilities into a single, verified, and reproducible build.

### What's the difference between kali-zen and arch-zen?

| Feature | kali-zen | arch-zen |
|---------|----------|----------|
| Purpose | Penetration testing, red teaming, forensics | Hardened workstation, development, crypto ops |
| Package manager | APT + Pacman | Pacman |
| Pre-installed tools | 600+ pentest tools | Minimal, user-selectable |
| Desktop | GNOME | KDE Plasma |
| Size | ~4.2 GB | ~2.8 GB |
| Best for | Offensive security professionals | Privacy-focused developers, traders, researchers |

### Is the Zen Suite free?

Yes. All components are open source or freely available. The custom Zen Suite tooling is released under the MIT license. See the [Manifest](ZEN-SUITE-MANIFEST.md) for full license details.

### Can I use Zen Suite for commercial purposes?

Yes. All included components are permissively licensed (MIT, BSD, Apache-2.0, GPL with commercial use provisions). Review individual component licenses before embedding in commercial products.

### How often is Zen Suite updated?

- **Base OS:** Rolling (Kali/Arch upstream)
- **Kernel:** Monthly (Zen patch set + security fixes)
- **Components:** Bi-weekly security patches, quarterly feature releases
- **Signatures:** Daily (BDE patrol, YARA, ClamAV)

---

## Installation & Setup

### Can I install Zen Suite alongside my existing OS?

Yes. Both `kali-zen` and `arch-zen` support dual-boot installation. During installation:
1. Choose "Manual partitioning"
2. Shrink your existing partition
3. Install Zen Suite in the freed space
4. GRUB will detect your existing OS

### How do I verify the ISO checksum?

```bash
# Download ISO and checksum
wget https://github.com/intricos777-dot/zen-suite/releases/download/v1.0.0/arch-zen-1.0.0-x86_64.iso
wget https://github.com/intricos777-dot/zen-suite/releases/download/v1.0.0/arch-zen-1.0.0-x86_64.iso.sha256sum

# Verify
sha256sum -c arch-zen-1.0.0-x86_64.iso.sha256sum
```

### How do I verify the GPG signature?

```bash
# Import release key
gpg --keyserver hkps://keys.openpgp.org --recv-keys ABCD1234

# Verify signature
gpg --verify arch-zen-1.0.0-x86_64.iso.gpg arch-zen-1.0.0-x86_64.iso
```

### Can I install Zen Suite in a VM?

Yes. QEMU/KVM, VirtualBox, and VMware Workstation/Fusion are supported. Use UEFI firmware and allocate at least 4 GB RAM.

**Recommended QEMU flags:**
```bash
qemu-system-x86_64 \
  -enable-kvm \
  -cpu host \
  -m 4096 \
  -smp 4 \
  -drive file=zen-vm.qcow2,format=qcow2 \
  -cdrom arch-zen-1.0.0-x86_64.iso \
  -boot d \
  -netdev user,id=net0 \
  -device e1000,netdev=net0 \
  -display gtk,gl=on
```

### How do I update the system?

```bash
# arch-zen
sudo pacman -Syu

# kali-zen
sudo apt update && sudo apt full-upgrade

# Update Zen Suite components
cd ~/zen-suite && git pull && ./install-zen.sh --components all
```

---

## Security & Hardening

### What hardening is applied by default?

See [SECURITY.md](SECURITY.md) for the complete hardening matrix. Key defaults:
- Full disk encryption with LUKS2
- TPM2 disk unlock (when available)
- SecureBoot enforced
- Kernel lockdown mode
- AppArmor + SELinux policies loaded
- Compiler hardening: Full RELRO, PIE, stack canaries, FORTIFY_SOURCE
- nftables default-deny firewall
- ASLR maximum randomization

### Is Secure Boot required?

No, but it is **strongly recommended**. Secure Boot ensures only signed code executes in the boot chain. Without Secure Boot:
- LUKS encryption is still protected
- Kernel hardening is still applied
- BDE patrols still run
- The boot chain is vulnerable to Evil Maid attacks

### How do I enroll Secure Boot keys?

```bash
# Install sbctl
sudo pacman -S sbctl

# Create and enroll keys
sudo sbctl create-keys
sudo sbctl enroll-keys

# Sign bootloader and kernel
sudo sbctl sign -s /boot/EFI/ZEN/grubx64.efi
sudo sbctl sign -s /boot/vmlinuz-linux-zen
```

### Can I disable specific hardening features?

Yes, but it is **not recommended**. Hardening can be disabled via:

```bash
# Disable AppArmor for a specific service
sudo aa-disable /usr/bin/firefox

# Disable kernel lockdown (not recommended)
# Edit /etc/kernel/cmdline and remove lockdown=confidentiality

# Adjust firewall rules
sudo nft add rule inet filter input ip protocol icmp accept
```

### Is the kernel tainted?

The Zen kernel may load unsigned modules (e.g., VirtualBox, NVIDIA). Check:
```bash
cat /proc/sys/kernel/tainted
# 0 = no taint
# 1 = proprietary module loaded
# 4096 = out-of-tree module loaded
```

To keep the kernel fully signed, use only in-tree modules.

---

## BDE Patrol & Integrity

### What happens if BDE patrol fails at boot?

If a critical boot-time check fails, the system halts and drops to a maintenance shell. You can:
1. Enter recovery passphrase
2. Run `bde-patrol --repair` (if false positive)
3. Boot from recovery media

### How do I update BDE patrol signatures?

```bash
sudo bde-patrol update --signatures
```

### Can BDE patrol slow down my system?

No. Runtime patrols are lightweight:
- File integrity checks: 5-minute intervals, delta-only
- Process tree scans: 1-minute intervals
- Memory impact: < 50 MB

### How do I exclude a directory from patrol?

```bash
sudo bde-patrol exclude /path/to/excluded/directory
```

### What's the difference between AIDE and BDE patrol?

| Feature | AIDE | BDE Patrol |
|---------|------|------------|
| Scope | File integrity only | Boot + runtime + network + process |
| Scheduling | On-demand | Automated (cron) |
| Remediation | None | Automatic alert + quarantine |
| Integration | Standalone | Integrated with signal guards |

---

## AI & Ollama

### Does Ollama send data to the cloud?

No. Ollama runs entirely locally with telemetry disabled (`OLLAMA_NO_EMBED=1`). Models are stored locally in `/usr/share/ollama/models/`.

### Can I use my GPU with Ollama?

Yes. Install the appropriate GPU drivers:

```bash
# NVIDIA
sudo pacman -S nvidia nvidia-utils nvidia-zen

# AMD
sudo pacman -S mesa mesa-amber

# Verify
ollama ps
nvidia-smi  # NVIDIA only
```

### How do I add a new model?

```bash
# Search models
ollama search llama

# Pull model
ollama pull llama3.1:70b

# List installed
ollama list

# Remove model
ollama rm llama3.1:8b
```

### Is my conversation data stored?

Hermes Agent conversation logs are stored in encrypted journals. Ollama does not store prompts. Both are subject to local-only processing.

### Can I run multiple models simultaneously?

Yes, but this requires significant RAM:
- 8B model: ~8 GB RAM
- 70B model: ~40 GB RAM (quantized)

---

## Cryptocurrency Tools

### Are my crypto keys stored securely?

Yes. API keys are stored in:
- Systemd credential store (preferred)
- Encrypted config files with restricted permissions
- Hardware tokens (YubiKey) for high-value operations

Never store keys in plaintext.

### What exchanges are supported?

`coinbase-agent-tools` uses the Coinbase CDP API natively. `crypto-bot` uses CCXT which supports 100+ exchanges including:
- Coinbase
- Binance
- Kraken
- Bybit
- OKX
- KuCoin

### How do I set trading limits?

```yaml
# /etc/crypto-bot/config.yaml
risk:
  max_position_size: 0.1  # 10% of portfolio
  daily_loss_limit: 0.05  # 5%
  max_drawdown: 0.15  # 15%
```

Limits are enforced at the application level and cannot be bypassed by API manipulation.

### Is paper trading supported?

Yes. Set `mode: paper` in the config. Paper trading uses live market data but simulates execution without real funds.

### What happens if the bot loses connection?

The bot pauses trading and alerts. On reconnection, it resumes with a risk check. If the market moved unfavorably during downtime, orders may be rejected.

---

## Hermes Agent

### What is Hermes Agent?

Hermes Agent is an AI agent framework that enables autonomous task execution, code generation, research, and system administration through natural language commands.

### How do I upgrade Hermes Agent?

```bash
# Via git
cd ~/zen-suite
git pull
./install-zen.sh --components hermes

# Via pip (if installed)
pip install --upgrade hermes-agent
```

### How do I configure Hermes Agent?

```bash
# Edit config
vim ~/.hermes/config.yaml

# Key settings
hermes:
  model: anthropic/claude-3-5-sonnet
  provider: anthropic
  tools:
    - terminal
    - browser
    - read_file
    - write_file
    - web_search
    - code_execution
  safety:
    require_confirmation: true
    allowed_paths:
      - /home/zen/projects
```

### Can Hermes Agent access my files?

Hermes Agent respects filesystem permissions. By default, it can only read files accessible to the user running the agent. Use `allowed_paths` to restrict access further.

### How do I view Hermes Agent logs?

```bash
# Recent logs
journalctl -u hermes-agent --since today

# Full log
journalctl -u hermes-agent

# Export
journalctl -u hermes-agent > ~/hermes-logs-$(date +%F).txt
```

---

## Troubleshooting

### System won't boot after kernel update

```bash
# Boot from recovery USB
# Chroot and reinstall kernel
arch-chroot /mnt
pacman -S linux-zen
grub-mkconfig -o /boot/grub/grub.cfg
```

### TPM2 unlock fails after BIOS update

BIOS updates reset TPM2 PCR values. Re-enroll:
```bash
sudo systemd-cryptenroll --tpm2-device=auto --tpm2-pcrs=0+2+4+7 /dev/nvme0n1p2
```

### Ollama won't start

```bash
# Check service status
systemctl status ollama

# Check logs
journalctl -u ollama --since today

# Common fix: reset models
ollama rm llama3.1:8b
ollama pull llama3.1:8b
```

### BDE patrol reports false positives

```bash
# Update signatures
sudo bde-patrol update --signatures

# Check excluded paths
sudo bde-patrol exclusions --list

# Temporarily disable (not recommended)
sudo systemctl mask bde-patrol-runtime
```

### Hermes Agent crashes with "context window exceeded"

Reduce input size or switch to a model with a larger context window:
```yaml
hermes:
  model: anthropic/claude-3-5-sonnet-200k  # 200k context
```

### Signal Guard blocks legitimate process

```bash
# Add exception
sudo signal-guard allow --process <process-name> --signal SIGTERM

# Or adjust policy
sudo vim /etc/signal-guard/config.yaml
```

### Disk encryption passphrase forgotten

Use the recovery key:
```bash
# During boot, press 'E' at GRUB
# Add: cryptkey=rootfs:/recovery.key
# Or boot from recovery media and unlock manually
cryptsetup open /dev/nvme0n1p2 cryptroot
```

### Wi-Fi not working after install

```bash
# Install drivers
sudo pacman -S broadcom-wl  # Broadcom
sudo pacman -S iwlwifi     # Intel
sudo pacman -S ath9k        # Atheros

# Restart network
sudo systemctl restart NetworkManager
```

### How do I report a security vulnerability?

Email **security@zen-suite.local** with:
- Affected component and version
- Reproduction steps
- Impact assessment
- Suggested remediation (if any)

We follow a 90-day disclosure policy.

---

## Still Have Questions?

- **GitHub Issues:** https://github.com/intricos777-dot/zen-suite/issues
- **Discussions:** https://github.com/intricos777-dot/zen-suite/discussions
- **Documentation:** https://intricos777-dot.github.io/zen-suite/
- **Security:** security@zen-suite.local

---

*End of FAQ*
