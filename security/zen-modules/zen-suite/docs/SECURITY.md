<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Zen Suite Security Model

> **Version:** 1.0.0  
> **Last Updated:** 2026-08-09  
> **Auditor:** Zen Suite Security Team  
> **Classification:** Public

---

## Table of Contents

1. [Security Principles](#security-principles)
2. [Threat Model](#threat-model)
3. [Defense-in-Depth Architecture](#defense-in-depth-architecture)
4. [BDE Patrol Coverage](#bde-patrol-coverage)
5. [Signal Guards](#signal-guards)
6. [Data Leakage Prevention](#data-leakage-prevention)
7. [Cryptographic Controls](#cryptographic-controls)
8. [Network Security](#network-security)
9. [Supply Chain Security](#supply-chain-security)
10. [Incident Response](#incident-response)

---

## Security Principles

Zen Suite is built on the following security principles:

1. **Zero Trust Architecture:** Every component, process, and network connection is verified and authorized.
2. **Least Privilege:** Services and users operate with the minimum privileges necessary.
3. **Defense in Depth:** Multiple overlapping security controls prevent single points of failure.
4. **Secure by Default:** Hardening is applied automatically; security is not opt-in.
5. **Attestation & Verification:** All builds are reproducible and verifiable.
6. **Ephemeral & Disposable:** Critical workloads can run in disposable containers or VMs.

---

## Threat Model

### Adversary Profiles

| Profile | Capabilities | Likelihood | Impact | Targeted Controls |
|---------|--------------|------------|--------|-------------------|
| **Script Kiddie** | Automated tools, known exploits | High | Low | ASLR, stack protection, fail2ban |
| **Cybercriminal** | Ransomware, phishing, credential theft | Medium | High | AppArmor/SELinux, disk encryption, MFA |
| **APT / Nation-State** | Zero-days, supply chain attacks, hardware implants | Low | Critical | SecureBoot, TPM2, firmware signing, network isolation |
| **Malicious Insider** | Authorized access, data exfiltration | Medium | High | Audit logging, DLP guards, signal monitoring |
| **Supply Chain Attacker** | Compromised upstream packages, build tampering | Medium | High | Reproducible builds, GPG verification, lockfile hashing |

### Attack Surface

| Surface | Entry Points | Mitigations |
|---------|--------------|-------------|
| **Network** | Rogue Wi-Fi, man-in-the-middle, port scanning | Firewall (nftables), encrypted tunnels, fail2ban |
| **Physical** | Cold boot, Evil Maid, USB attacks | Full disk encryption, TPM2, secure boot, screen lock |
| **Firmware** | BIOS/UEFI implants, option ROM tampering | SecureBoot, TPM2 measured boot, firmware whitelisting |
| **OS Kernel** | Privilege escalation, memory corruption | Hardened kernel patches, SMEP/SMAP, KPTI, retpoline |
| **Applications** | Buffer overflows, injection, XSS | PIE, FORTIFY_SOURCE, sandboxing (firejail), compiler hardening |
| **Supply Chain** | Compromised packages, malicious updates | Reproducible builds, lockfiles, GPG verification |
| **Data** | Unencrypted storage, weak cryptography | LUKS2, AES-256-XTS, RAM encryption where available |
| **AI/Automation** | Prompt injection, model poisoning | Local-only inference, signal guards, input sanitization |

---

## Defense-in-Depth Architecture

### Layer 1: Hardware & Firmware Security

- **SecureBoot:** Enforced boot chain with signed bootloader, kernel, and initramfs
- **TPM2:** Hardware root of trust for disk encryption and attestation
- **IOMMU:** DMA protection against Thunderbolt/FireWire attacks
- **SMT Disable:** Optional (recommended for highly sensitive environments) to mitigate speculative execution attacks
- **Microcode Updates:** Latest Intel/AMD microcode applied during build

### Layer 2: Boot & Kernel Hardening

- **Zen Patch Set:** Reduced attack surface, improved scheduler, disabled unnecessary subsystems
- **Kernel Lockdown:** Enforced via `lockdown.conf` — signed modules only, /dev/mem blocked
- **KASLR:** Kernel address space layout randomization
- **KPTI:** Kernel page table isolation
- **SMEP/SMAP:** Supervisor mode execution/access prevention
- **FORTIFY_SOURCE:** Buffer overflow detection in glibc
- **CONFIG_RANDOMIZE_MEMORY:** Physical memory randomization

### Layer 3: Mandatory Access Control

- **AppArmor (primary):** Per-application profiles for all system daemons
- **SELinux (secondary):** MLS/MCS labels for high-security contexts
- **Combined Mode:** Both frameworks active; AppArmor for userland, SELinux for kernel-space policy

### Layer 4: Runtime Integrity

- **BDE Patrol Framework:** Automated boot-time and scheduled integrity checks
- **AIDE:** File integrity monitoring with baseline database
- **rkhunter + chkrootkit:** Rootkit detection
- **Auditd:** Comprehensive audit logging with remote forwarding capability
- **Systemd Watchdog:** Service health monitoring and auto-restart

### Layer 5: Application Hardening

- **Compiler Hardening:** Full RELRO, PIE, stack canaries, immediate binding for all packages
- **Sandboxing:** firejail profiles for browsers, office suite, and untrusted applications
- **Seccomp:** System call filtering for containerized workloads
- **Namespace Isolation:** Network, PID, mount, and UTS namespaces for services
- **Capability Restrictions:** Linux capabilities dropped for non-root processes

### Layer 6: Network Security

- **nftables:** Stateful firewall with default-deny ingress policy
- **Fail2Ban:** Dynamic IP blocking for SSH, HTTP, and application-level attacks
- **DNSSEC:** Validating resolver configured
- **WireGuard:** Kernel-mode VPN for outbound connectivity
- **Tor:** Anonymizing network for sensitive traffic

---

## BDE Patrol Coverage

### Patrol Phases

| Phase | Timing | Scope | Actions |
|-------|--------|-------|---------|
| **Boot-Time Patrol (Phase 0)** | Pre-root mount | Boot chain, firmware, kernel | Verify GRUB, kernel, initramfs signatures; check TPM2 PCR values; detect Evil Maid |
| **Early Boot (Phase 1)** | Initramfs | Disk encryption, early filesystem | Verify LUKS header integrity; check for disk tampering |
| **Root Mount (Phase 2)** | Post-root mount | Root filesystem | AIDE baseline comparison; verify critical system files |
| **Runtime (Phase 3)** | Periodic (cron) | Live system | Memory scan; process tree validation; network connection audit; file integrity checks |
| **Shutdown (Phase 4)** | System halt | TPM2 quote generation | Generate and sign TPM2 quote; update audit log |

### Patrol Coverage Matrix

| Component | Boot-Time | Runtime | Remediation | Alert |
|-----------|-----------|---------|-------------|-------|
| Bootloader (GRUB) | ✓ | — | Halt boot | Critical |
| Kernel image | ✓ | — | Halt boot | Critical |
| Initramfs | ✓ | — | Halt boot | Critical |
| LUKS header | ✓ | — | Maintenance mode | Critical |
| Root filesystem | ✓ | ✓ | Log + alert | High |
| /etc/passwd, shadow | ✓ | ✓ | Lock account | Critical |
| /etc/sudoers | ✓ | ✓ | Disable sudo | Critical |
| Systemd units | ✓ | ✓ | Disable service | High |
| Network interfaces | — | ✓ | Block interface | High |
| Running processes | — | ✓ | Kill process | Medium |
| Kernel modules | — | ✓ | Unload module | High |
| Open ports | — | ✓ | Block port | Medium |
| SSH keys | ✓ | ✓ | Disable SSH | Critical |
| GPG keys | ✓ | ✓ | Alert + quarantine | High |
| Ollama models | — | ✓ | Quarantine model | Medium |
| Hermes config | ✓ | ✓ | Disable agent | High |

### BDE Patrol Configuration

```bash
# /etc/bde-patrol/config.yaml
bde_patrol:
  phases:
    boot_time:
      enabled: true
      halt_on_failure: true
      checks:
        - grub_signature
        - kernel_integrity
        - luks_header
        - tpm2_pcr
    runtime:
      interval: 300  # 5 minutes
      halt_on_failure: false
      checks:
        - aide_delta
        - process_tree
        - open_ports
        - kernel_modules
        - file_integrity
  exclusions:
    - /var/log/journal
    - /tmp
    - /var/tmp
    - /home/*/.cache
  notifications:
    - systemd-notify
    - syslog
    - remote_syslog:
        server: audit.zen-suite.local
        port: 514
        protocol: tcp
```

---

## Signal Guards

Signal Guards monitor and protect sensitive system signals, process communications, and inter-process interactions.

### Guard Architecture

```
┌─────────────────────────────────────────────┐
│               Signal Guard Daemon            │
│  ┌─────────────┐  ┌─────────────┐           │
│  │ SIG Monitor │  │ IPC Monitor │           │
│  └──────┬──────┘  └──────┬──────┘           │
│         │                │                  │
│  ┌──────▼────────────────▼──────┐           │
│  │        Policy Engine         │           │
│  └──────────────┬───────────────┘           │
│                 │                            │
│  ┌──────────────▼───────────────┐           │
│  │      Response Dispatcher     │           │
│  └──────────────────────────────┘           │
└─────────────────────────────────────────────┘
```

### Guard Categories

| Guard Type | Protected Signals | Policy | Action |
|------------|------------------|--------|--------|
| **SIGTERM Guard** | SIGTERM, SIGINT | Allow only from systemd/user session | Audit + allow |
| **SIGKILL Guard** | SIGKILL | Block for protected processes | Block + alert |
| **SIGSTOP Guard** | SIGSTOP, SIGCONT | Block for critical services | Block + alert |
| **IPC Monitor** | D-Bus, Unix sockets, pipes | Whitelist allowed senders | Audit + filter |
| **ptrace Guard** | PTRACE_ATTACH | Block non-parent attachment | Block + alert |
| **Core Dump Guard** | SIGABRT, SIGSEGV, core patterns | Restrict core dumps to root | Block + sanitize |

### Signal Guard Configuration

```bash
# /etc/signal-guard/config.yaml
signal_guard:
  daemon:
    enabled: true
    user: signal-guard
    group: signal-guard
    capabilities:
      - CAP_SYS_PTRACE
      - CAP_NET_ADMIN

  policies:
    - name: protect-systemd
      signals: [SIGTERM, SIGSTOP, SIGKILL]
      processes: ["systemd", "systemd-logind", "systemd-journald"]
      action: block_and_alert

    - name: protect-bde
      signals: [SIGTERM, SIGSTOP, SIGKILL]
      processes: ["bde-patrol", "aide"]
      action: block_and_alert

    - name: protect-hermes
      signals: [SIGTERM, SIGSTOP, SIGKILL]
      processes: ["hermes-agent", "hermes-self-evolve"]
      action: audit_and_allow

  ipc_rules:
    - path: /run/systemd/private
      allowed_users: [root, systemd-coredump]
      action: filter

    - path: /run/dbus/system_bus_socket
      allowed_senders: [systemd, NetworkManager, bluetoothd]
      action: filter

  logging:
    level: info
    destination: /var/log/signal-guard/audit.log
    remote_forward: true
    remote_server: audit.zen-suite.local:514
```

---

## Data Leakage Prevention

### Classification Levels

| Level | Description | Controls |
|-------|-------------|----------|
| **Public** | Non-sensitive, public documentation | No special controls |
| **Internal** | Internal communications, non-sensitive configs | Access control, encryption at rest |
| **Confidential** | Source code, API keys, trading strategies | Encryption in transit/rest, audit logging, DLP guards |
| **Restricted** | Keys, credentials, PII, malware samples | Air-gapped access, hardware tokens, split knowledge |

### DLP Guards

Zen Suite implements data leakage prevention at multiple layers:

#### Kernel-Level DLP

```bash
# /etc/modprobe.d/zen-dlp.conf
# Block unencrypted data exfiltration channels
install cramfs /bin/false
install freevxfs /bin/false
install jffs2 /bin/false
install hfs /bin/false
install hfsplus /bin/false
install squashfs /bin/false
install udf /bin/false
install vfat /bin/false

# Disable unprivileged user namespaces (prevents container breakout)
kernel.unprivileged_userns_clone=0

# Disable bpf() JIT to prevent JIT spraying
kernel.kexec_load_disabled=1
kernel.dmesg_restrict=1
kernel.perf_event_paranoid=3
```

#### Application-Level DLP

| Application | Data Type | Prevention Mechanism |
|-------------|-----------|----------------------|
| Firefox/Chromium | Web data, cookies, form data | Encrypted profile, auto-purge, container isolation |
| Thunderbird | Email content | PGP encryption, local-only storage |
| Signal | Messages | E2E encryption, sealed sender |
| Ollama | Model weights, prompts | Local-only inference, no telemetry |
| Hermes Agent | Conversation logs | Encrypted journal, auto-rotation |
| crypto-bot | Trading data, API keys | Encrypted config, encrypted IPC |
| Git repositories | Source code | Commit signing, encrypted remotes |

#### Network-Level DLP

- **DNS-over-HTTPS/TLS:** All DNS queries encrypted
- **Egress Filtering:** Only whitelisted ports/protocols allowed outbound
- **VPN Enforcement:** All external traffic routed through WireGuard or Tor
- **Split Tunneling:** Sensitive traffic stays local; only necessary traffic exits

### Data Sanitization

```bash
# Secure file deletion
shred -vfz -n 3 /path/to/sensitive/file

# Secure free space wipe
secure-delete --method gutmann /mount/point

# RAM sanitization on shutdown
echo 3 > /proc/sys/vm/drop_caches  # Clear page cache
```

---

## Cryptographic Controls

### Encryption Standards

| Use Case | Algorithm | Key Size | Mode | Key Derivation |
|----------|-----------|----------|------|----------------|
| Disk Encryption | AES-256-XTS | 512-bit | XTS | PBKDF2-SHA512 (800k iterations) |
| File Encryption | AES-256-GCM | 256-bit | GCM | Argon2id |
| SSH Host Keys | Ed25519 | 256-bit | EdDSA | — |
| SSH User Keys | Ed25519 | 256-bit | EdDSA | — |
| GPG Keys | RSA-4096 / Ed25519 | 4096-bit / 256-bit | RSA / EdDSA | Argon2id |
| TLS Certificates | ECDSA P-384 | 384-bit | ECDSA | — |
| Signal Guard Keys | X25519 | 256-bit | ECDH | — |
| VPN (WireGuard) | Curve25519 | 256-bit | ECDH | — |
| TPM2 Sealing | AES-256-CMAC | 256-bit | CMAC | — |

### Key Management

- **Root of Trust:** TPM2 stores disk encryption keys
- **Key Rotation:** SSH and TLS keys rotated every 90 days
- **Hardware Tokens:** YubiKey 5 Series recommended for GPG/SSH/FIDO2
- **Split Knowledge:** Critical operations require multi-party authorization

---

## Network Security

### Firewall Policy (nftables)

```nft
#!/usr/bin/nft -f
flush ruleset

table inet filter {
  chain input {
    type filter hook input priority 0; policy drop;
    ct state established,related accept
    iif lo accept
    ip protocol icmp icmp type echo-request accept
    tcp dport { 22, 80, 443 } accept
    udp dport { 53, 123 } accept
    reject
  }

  chain forward {
    type filter hook forward priority 0; policy drop;
  }

  chain output {
    type filter hook output priority 0; policy accept;
  }
}
```

### SSH Hardening

```bash
# /etc/ssh/sshd_config
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
KbdInteractiveAuthentication no
ChallengeResponseAuthentication no
UsePAM yes
X11Forwarding no
PermitTunnel no
AllowTcpForwarding no
GatewayPorts no
PermitTTY yes
ClientAliveInterval 300
ClientAliveCountMax 2
LoginGraceTime 30
MaxAuthTries 2
MaxSessions 5

# Allow specific users
AllowUsers zen admin
```

### TLS Configuration

```bash
# /etc/ssl/openssl.cnf (partial)
[system_default_sect]
MinProtocol = TLSv1.3
CipherString = TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256:TLS_AES_128_GCM_SHA256
Options = ServerPreference,NoTicket,NoResumptionOnRenegotiation
```

---

## Supply Chain Security

### Package Integrity

```bash
# Arch Linux package signing (arch-zen)
# /etc/pacman.conf
[options]
SigLevel = Required DatabaseOptional
LocalFileSigLevel = Required
RemoteFileSigLevel = Required

# Kali Linux package signing (kali-zen)
# Kali packages are signed by Kali repository keys
apt-key adv --keyserver keyserver.ubuntu.com --recv-keys <KALI-KEY-ID>
```

### Reproducible Build Verification

```bash
# Rebuild and compare
./build.sh --variant arch-zen --reproducible
diffoscope --text previous.iso new.iso | less
```

### Dependency Lockfile

All Zen Suite components use lockfiles to prevent supply chain drift:

- **Python:** `requirements.txt` with pinned versions + hashes
- **Node.js:** `package-lock.json`
- **Rust:** `Cargo.lock`
- **Arch/PKGBUILD:** Checksums array with exact hashes
- **RPM:** `zen-suite.spec` with exact source URLs and checksums

---

## Incident Response

### Incident Classification

| Severity | Definition | Response Time | Notification |
|----------|------------|---------------|--------------|
| **P0 - Critical** | Active exploitation, system compromise | Immediate | Security team + on-call |
| **P1 - High** | Potential compromise, privilege escalation | 1 hour | Security team |
| **P2 - Medium** | Policy violation, suspicious activity | 4 hours | Security team |
| **P3 - Low** | Anomaly, informational alert | 24 hours | Log + monitor |

### Automated Response Actions

| Trigger | Automatic Action | Manual Review |
|---------|------------------|---------------|
| BDE patrol failure | Halt boot / maintenance mode | Yes |
| Signal guard violation | Kill offending process, quarantine | Yes |
| Fail2Ban trigger | IP block (24h) | If false positive |
| Audit log anomaly | Alert + snapshot | Yes |
| TPM2 quote mismatch | Lock disk, require recovery key | Yes |
| Hermes evolution anomaly | Rollback + pause | Yes |

### Recovery Procedures

```bash
# Emergency recovery (from live USB)
# 1. Unlock LUKS
cryptsetup open /dev/nvme0n1p2 cryptroot

# 2. Mount filesystems
mount /dev/mapper/cryptroot /mnt
mount /dev/nvme0n1p1 /mnt/boot

# 3. Chroot and restore
arch-chroot /mnt
pacman -Syu  # or apt update && apt upgrade

# 4. Regenerate initramfs
mkinitcpio -P

# 5. Reinstall bootloader if needed
grub-install --target=x86_64-efi --efi-directory=/boot --bootloader-id=ZEN
grub-mkconfig -o /boot/grub/grub.cfg

# 6. Exit and reboot
exit
reboot
```

---

## Security Audit Reports

- **Kali Zen Audit:** `docs/audits/kali-zen-audit-2024-08.pdf` (internal)
- **Arch Zen Audit:** `docs/audits/arch-zen-audit-2024-08.pdf` (internal)
- **Kernel Hardening Report:** `docs/audits/kernel-hardening-2024-08.pdf` (internal)

---

*End of Security Model*
