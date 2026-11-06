<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Zen Suite

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/intricos777-dot/zen-suite/releases)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)](https://github.com/intricos777-dot/zen-suite/actions)

> Hardened Linux environments for security research, AI-driven operations, and cryptocurrency automation.

---

## What is Zen Suite?

Zen Suite is a curated collection of hardened Linux distributions designed for:
- **Security Research & Penetration Testing** (kali-zen)
- **Privacy-Focused Development & Crypto Trading** (arch-zen)
- **AI-Powered Automation** (Ollama + Hermes Agent)
- **Continuous Self-Evolution** (BDE patrols + signal guards)

### Variants

| Variant | Base | Size | Best For |
|---------|------|------|----------|
| **kali-zen** | Kali Linux Rolling | 4.2 GB | Red teaming, forensics, pentesting |
| **arch-zen** | Arch Linux (Zen kernel) | 2.8 GB | Development, crypto ops, AI research |

---

## Quick Start

### Download

```bash
# arch-zen
wget https://github.com/intricos777-dot/zen-suite/releases/download/v1.0.0/arch-zen-1.0.0-x86_64.iso
wget https://github.com/intricos777-dot/zen-suite/releases/download/v1.0.0/arch-zen-1.0.0-x86_64.iso.sha256sum
sha256sum -c arch-zen-1.0.0-x86_64.iso.sha256sum

# kali-zen
wget https://github.com/intricos777-dot/zen-suite/releases/download/v1.0.0/kali-zen-1.0.0-amd64.iso
wget https://github.com/intricos777-dot/zen-suite/releases/download/v1.0.0/kali-zen-1.0.0-amd64.iso.sha256sum
sha256sum -c kali-zen-1.0.0-amd64.iso.sha256sum
```

### Verify Signature

```bash
gpg --keyserver hkps://keys.openpgp.org --recv-keys ABCD1234
gpg --verify arch-zen-1.0.0-x86_64.iso.gpg arch-zen-1.0.0-x86_64.iso
```

### Install

See [INSTALL.md](docs/INSTALL.md) for step-by-step instructions.

---

## Components

- **[local-function-guard](docs/COMPONENTS.md#local-function-guard)** — Kernel-level function call integrity monitoring
- **[BDE Patrols](docs/COMPONENTS.md#bde-patrols)** — Boot-time and runtime integrity verification
- **[Ollama Hardening](docs/COMPONENTS.md#ollama-hardening)** — Local LLM runtime with strict security controls
- **[coinbase-agent-tools](docs/COMPONENTS.md#coinbase-agent-tools)** — Coinbase CDP agentic wallet toolkit
- **[crypto-bot](docs/COMPONENTS.md#crypto-bot)** — Automated crypto trading framework
- **[lia-cli](docs/COMPONENTS.md#lia-cli)** — Session handoff and verification CLI
- **[lin-antimalware-tools](docs/COMPONENTS.md#lin-antimalware-tools)** — Linux-native antimalware detection
- **[hermes-self-evolve](docs/COMPONENTS.md#hermes-self-evolve)** — Autonomous self-evolution framework

---

## Security Features

- **Full Disk Encryption:** LUKS2 with AES-256-XTS
- **TPM2 Unlock:** Hardware root of trust for disk encryption
- **SecureBoot:** Enforced boot chain with signed components
- **Kernel Hardening:** Zen patch set + custom hardening patches
- **Mandatory Access Control:** AppArmor + SELinux
- **BDE Patrols:** Continuous boot-time and runtime integrity verification
- **Signal Guards:** Process signal monitoring and filtering
- **DLP Guards:** Kernel and application-level data leakage prevention
- **Compiler Hardening:** Full RELRO, PIE, stack canaries, FORTIFY_SOURCE

See [SECURITY.md](docs/SECURITY.md) for the complete security model.

---

## Documentation

| Document | Description |
|----------|-------------|
| [ZEN-SUITE-MANIFEST.md](docs/ZEN-SUITE-MANIFEST.md) | Complete inventory of all components |
| [INSTALL.md](docs/INSTALL.md) | Step-by-step installation guide |
| [SECURITY.md](docs/SECURITY.md) | Security model, threat model, and hardening |
| [COMPONENTS.md](docs/COMPONENTS.md) | Detailed component documentation |
| [FAQ.md](docs/FAQ.md) | Common questions and troubleshooting |

---

## Building from Source

```bash
git clone https://github.com/intricos777-dot/zen-suite.git
cd zen-suite
./build.sh --variant arch-zen
```

### Build as RPM

```bash
rpmbuild -ba zen-suite.spec
```

### Build as Arch Package

```bash
makepkg -s
```

---

## Reproducible Builds

Zen Suite ISOs are built using reproducible build techniques:

```bash
./build.sh --variant arch-zen --reproducible
diffoscope --text previous.iso new.iso | less
```

Build environment: `docker.io/library/archlinux:base-2024.08.01`

---

## Support

- **Issues:** https://github.com/intricos777-dot/zen-suite/issues
- **Discussions:** https://github.com/intricos777-dot/zen-suite/discussions
- **Security:** security@zen-suite.local

---

## License

Zen Suite is released under the MIT License. See [LICENSE](LICENSE) for details.

Individual components retain their original licenses. See [ZEN-SUITE-MANIFEST.md](docs/ZEN-SUITE-MANIFEST.md) for full attribution.

---

*Built with security in mind.*

---

## Credits

- **OperaGXM mods** — sourced from the OperaGX modding community on Discord
- Join the suite Discord for mod community credits/details.

