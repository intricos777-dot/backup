<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Zen Suite Components Reference

> **Version:** 1.0.0  
> **Last Updated:** 2026-08-09

This document provides detailed documentation for each component included in the Zen Suite.

---

## Table of Contents

1. [local-function-guard](#local-function-guard)
2. [BDE Patrols](#bde-patrols)
3. [Ollama Hardening](#ollama-hardening)
4. [coinbase-agent-tools](#coinbase-agent-tools)
5. [crypto-bot](#crypto-bot)
6. [lia-cli](#lia-cli)
7. [lin-antimalware-tools](#lin-antimalware-tools)
8. [hermes-self-evolve](#hermes-self-evolve)

---

## local-function-guard

### Overview

`local-function-guard` is a kernel-level and userspace integrity monitoring system that protects local function calls and system call interfaces from tampering, hooking, and injection attacks.

### Purpose

- Detect inline function hooking (e.g., LD_PRELOAD, kernel module hooks)
- Validate function prologues/epilogues at runtime
- Enforce read-only memory protections for critical code segments
- Alert on unauthorized modification of critical functions

### Architecture

```
┌──────────────────────────────────────────────┐
│              local-function-guard             │
│                                               │
│  ┌─────────────┐  ┌─────────────────────┐    │
│  │ Baseline DB │  │   Runtime Monitor   │    │
│  │ (SHA256)    │◄─│  (ptrace + eBPF)    │    │
│  └─────────────┘  └──────────┬──────────┘    │
│                              │                 │
│                     ┌────────▼──────────┐     │
│                     │  Policy Engine    │     │
│                     └────────┬──────────┘     │
│                              │                 │
│                     ┌────────▼──────────┐     │
│                     │  Alert Dispatcher │     │
│                     └───────────────────┘     │
└──────────────────────────────────────────────┘
```

### Protected Functions

| Function | Library | Purpose |
|----------|---------|---------|
| `open`, `openat` | libc | File opening |
| `read`, `write` | libc | File I/O |
| `execve` | libc | Process execution |
| `connect` | libc | Network connections |
| `recv`, `send` | libc | Network I/O |
| `ptrace` | libc | Process tracing |
| `clone` | libc | Process creation |
| `memfd_create` | libc | Anonymous file creation |
| `mprotect` | libc | Memory protection changes |
| `mmap` | libc | Memory mapping |

### Configuration

```yaml
# /etc/local-function-guard/config.yaml
local_function_guard:
  mode: enforcement  # monitor | enforcement
  baselines:
    - /usr/lib/libc.so.6
    - /usr/lib64/ld-linux-x86-64.so.2
    - /usr/bin/systemd
    - /usr/bin/sshd
    - /usr/bin/ollama
    - /usr/bin/hermes-agent
  checks:
    - prologue_integrity
    - section_rox
    - relro_verification
    - got_plt_integrity
  actions:
    violation:
      - alert
      - quarantine  # if enforcement mode
      - snapshot
  notifications:
    - journald
    - syslog
```

### Usage

```bash
# Check guard status
local-function-guard status

# Generate baseline
local-function-guard baseline --update

# Run manual scan
local-function-guard scan --full

# View recent violations
local-function-guard violations --tail 20
```

---

## BDE Patrols

### Overview

The BDE (Boot-time & Data Integrity) Patrol Framework provides continuous integrity monitoring of the entire system, from firmware to running processes.

### Components

1. **Boot-Time Patrols** — Pre-root and early-boot integrity verification
2. **Runtime Patrols** — Scheduled and event-driven integrity checks
3. **Antimalware Bridge** — Linux-native malware detection and quarantine

### Boot-Time Patrol Flow

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  GRUB    │───►│  Kernel  │───►│ Initrd   │───►│  Root    │
│  Verify  │    │  Verify  │    │  Verify  │    │  Verify  │
└──────────┘    └──────────┘    └──────────┘    └──────────┘
       │               │               │               │
       ▼               ▼               ▼               ▼
  SecureBoot      Kernel sig      LUKS check      AIDE check
  PCR quote       Lockdown        TPM2 enroll     FIM baseline
```

### Runtime Patrol Schedules

| Patrol | Interval | Scope |
|--------|----------|-------|
| File Integrity | 5 minutes | /etc, /bin, /sbin, /usr/bin, /usr/sbin |
| Process Tree | 1 minute | All running processes |
| Network Audit | 2 minutes | Open ports, connections, sockets |
| Kernel Module Check | 10 minutes | Loaded modules |
| SSH Key Rotation | 90 days | /etc/ssh/ssh_host_* |
| GPG Key Expiry | 7 days | Keyring validity |

### Antimalware Bridge

```bash
# Update signatures
bde-patrol update --signatures

# Scan system
bde-patrol scan --target /home

# Quarantine detected item
bde-patrol quarantine /path/to/suspicious/file

# View quarantine
bde-patrol quarantine --list
```

### Configuration

```bash
# /etc/bde-patrol/patrols.yaml
patrols:
  boot_time:
    enabled: true
    halt_on_failure: true
    checks:
      - name: grub_signature
        action: halt
      - name: kernel_integrity
        action: halt
      - name: luks_header
        action: maintenance
      - name: tpm2_pcr
        action: alert

  runtime:
    interval: 300
    checks:
      - name: aide_delta
        action: alert
      - name: process_tree
        action: alert
      - name: open_ports
        action: alert
      - name: kernel_modules
        action: alert
```

---

## Ollama Hardening

### Overview

Ollama is configured with strict security controls to prevent model extraction, prompt injection escape, and unauthorized access.

### Hardening Measures

| Control | Implementation |
|---------|----------------|
| Local-only binding | Listens on `127.0.0.1:11434` only |
| No telemetry | `OLLAMA_NO_EMBED=1` environment variable |
| Model isolation | Each model runs in separate namespace |
| Memory limits | cgroup v2 memory limits per model |
| Network disable | `--no-network` flag prevents external access |
| Prompt sanitization | Input filter strips escape sequences |
| Log redaction | API keys and secrets redacted from logs |

### Configuration

```bash
# /etc/ollama/ollama.conf
OLLAMA_HOST=127.0.0.1
OLLAMA_PORT=11434
OLLAMA_NO_EMBED=1
OLLAMA_NUM_PARALLEL=4
OLLAMA_MAX_LOADED_MODELS=2
OLLAMA_KEEP_ALIVE=-1
OLLAMA_FLASH_ATTENTION=1
OLLAMA_KV_CACHE_TYPE=q8_0

# Systemd override
# /etc/systemd/system/ollama.service.d/hardening.conf
[Service]
ProtectSystem=strict
ProtectHome=read-only
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
RestrictSUIDSGID=yes
RestrictRealtime=yes
RestrictNamespaces=yes
NoNewPrivileges=yes
SystemCallFilter=@system-service
SystemCallErrorNumber=EPERM
MemoryDenyWriteExecute=yes
LockPersonality=yes
```

### Default Models

| Model | Size | Purpose |
|-------|------|---------|
| `llama3.1:8b` | 4.7 GB | General-purpose reasoning |
| `mistral:7b` | 4.1 GB | Fast inference, multilingual |
| `codellama:7b` | 3.8 GB | Code generation and analysis |

### Usage

```bash
# Start service
sudo systemctl start ollama

# Pull model
ollama pull llama3.1:8b

# Run inference
ollama run llama3.1:8b "Explain quantum computing"

# API usage
curl -X POST http://localhost:11434/api/generate \
  -d '{"model": "llama3.1:8b", "prompt": "Hello"}'
```

---

## coinbase-agent-tools

### Overview

`coinbase-agent-tools` provides a secure, authenticated interface to Coinbase Developer Platform (CDP) for agentic cryptocurrency operations.

### Features

- **Wallet Management:** Create, import, and manage wallets via CDP API
- **Transaction Signing:** Secure transaction construction and signing
- **Balance Queries:** Real-time balance and portfolio tracking
- **Smart Contract Interaction:** Deploy and interact with contracts
- **WebSocket Feeds:** Real-time price and event feeds

### Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  coinbase-   │────►│   Signal     │────►│   Hermes     │
│  agent-tools │     │   Guard      │     │   Agent      │
└──────────────┘     └──────────────┘     └──────────────┘
         │
         ▼
┌──────────────┐
│  Coinbase    │
│  CDP API     │
│  (HTTPS)     │
└──────────────┘
```

### Configuration

```bash
# /etc/coinbase-agent-tools/config.yaml
coinbase_agent_tools:
  api:
    base_url: https://api.coinbase.com
    api_key: "${COINBASE_API_KEY}"
    api_secret: "${COINBASE_API_SECRET}"
    timeout: 30

  security:
    confirm_withdrawals: true
    require_hardware_key: true
    max_transaction: 10000  # USD
    daily_limit: 50000  # USD
    whitelist_addresses: true

  monitoring:
    signal_guard: true
    audit_log: true
    webhook_alerts: false

  wallets:
    - name: "primary"
      network: "base-mainnet"
      address: "0x..."
      type: "evm"
```

### Security Controls

| Control | Implementation |
|---------|----------------|
| API key storage | Systemd credential store or environment injection |
| Transaction limits | Hard limits in config |
| Whitelisting | Withdrawal addresses must be pre-approved |
| Audit logging | All operations logged to syslog |
| Signal guard integration | Protected from SIGKILL/SIGSTOP |
| Hardware key | YubiKey required for withdrawals |

### Usage

```bash
# Check wallet balance
coinbase-agent balance --wallet primary

# Send transaction (requires YubiKey confirmation)
coinbase-agent send --to 0x... --amount 0.1 --asset ETH

# View transaction history
coinbase-agent history --wallet primary --limit 50

# Monitor prices
coinbase-agent monitor --pair ETH-USD
```

---

## crypto-bot

### Overview

`crypto-bot` is an automated cryptocurrency trading framework designed for strategy backtesting, paper trading, and live trading with strict risk controls.

### Features

- **Multiple Exchanges:** CCXT-powered support for 100+ exchanges
- **Strategy Engine:** Built-in and custom trading strategies
- **Risk Management:** Position sizing, stop-loss, take-profit automation
- **Backtesting:** Historical data replay with realistic simulation
- **Paper Trading:** Risk-free simulation with live market data
- **Portfolio Tracking:** Real-time P&L and analytics

### Architecture

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Strategy    │───►│   Risk       │───►│  Exchange    │
│  Engine      │    │   Manager    │    │  Adapter     │
│  (Python)    │    │   (Go)       │    │  (CCXT)      │
└──────────────┘    └──────────────┘    └──────────────┘
         │
         ▼
┌──────────────┐
│  Redis       │
│  (Market     │
│   Data)      │
└──────────────┘
```

### Configuration

```yaml
# /etc/crypto-bot/config.yaml
crypto_bot:
  mode: paper  # paper | live
  exchange: coinbase
  api_key: "${EXCHANGE_API_KEY}"
  api_secret: "${EXCHANGE_API_SECRET}"

  risk:
    max_position_size: 0.1  # 10% of portfolio
    stop_loss: 0.02  # 2%
    take_profit: 0.05  # 5%
    max_drawdown: 0.15  # 15%
    daily_loss_limit: 0.05  # 5%

  strategies:
    - name: "momentum"
      enabled: true
      params:
        lookback: 20
        threshold: 0.03
    - name: "mean_reversion"
      enabled: true
      params:
        window: 50
        std_dev: 2.0

  logging:
    level: info
    file: /var/log/crypto-bot/strategy.log
```

### Risk Controls

| Control | Limit | Enforcement |
|---------|-------|-------------|
| Position size | 10% of portfolio | Hard block |
| Stop loss | 2% per trade | Automatic |
| Take profit | 5% per trade | Automatic |
| Max drawdown | 15% of portfolio | Pause trading |
| Daily loss | 5% of portfolio | Stop for 24h |
| Order rate | 10 orders/minute | Rate limiter |

### Usage

```bash
# Start bot
crypto-bot start

# Check status
crypto-bot status

# View portfolio
crypto-bot portfolio

# Backtest strategy
crypto-bot backtest --strategy momentum --start 2024-01-01 --end 2024-06-01

# Switch to live (requires confirmation)
crypto-bot mode live --confirm
```

---

## lia-cli

### Overview

`lia-cli` (Live Interactive Agent CLI) manages Hermes session handoff, verification, and continuity across agent restarts and hardware failures.

### Features

- Session state export/import
- Automatic session verification
- Handoff protocols between agents
- Crash recovery and checkpoint management
- Multi-session coordination

### Architecture

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  Hermes      │───►│  lia-cli     │───►│  Hermes      │
│  Agent A     │    │  Handoff     │    │  Agent B     │
│  (crash)     │    │  Protocol    │    │  (resume)    │
└──────────────┘    └──────────────┘    └──────────────┘
         │
         ▼
┌──────────────┐
│  Session     │
│  State Store │
│  (encrypted) │
└──────────────┘
```

### Configuration

```bash
# /etc/lia-cli/config.yaml
lia_cli:
  storage:
    path: /var/lib/lia-cli/sessions
    encryption: aes-256-gcm
    key_file: /etc/lia-cli/master.key

  verification:
    enabled: true
    interval: 300
    checkpoint_after: 60m

  handoff:
    max_wait: 30s
    require_signature: true
    cooldown: 5m
```

### Usage

```bash
# Check session status
lia status

# Export session state
lia export --session-id <id> --output /backup/session.state

# Import and resume
lia import --input /backup/session.state --resume

# Verify session integrity
lia verify --session-id <id>

# List available sessions
lia list --all
```

---

## lin-antimalware-tools

### Overview

`lin-antimalware-tools` is a collection of Linux-native antimalware detection, quarantine, and remediation tools.

### Components

| Tool | Purpose |
|------|---------|
| `lam-scan` | Deep filesystem and memory scan |
| `lam-quarantine` | Secure isolation of detected threats |
| `lam-signature-update` | Update YARA/ClamAV signatures |
| `lam-report` | Generate forensic reports |
| `lam-monitor` | Real-time filesystem monitoring |

### Detection Methods

- **Signature-based:** YARA rules, ClamAV signatures
- **Heuristic:** Behavioral analysis, entropy detection
- **Anomaly-based:** Deviation from baseline (AIDE)
- **Memory-based:** Volatility-style memory forensics

### Configuration

```bash
# /etc/lam/config.yaml
lin_antimalware:
  scan:
    paths:
      - /home
      - /tmp
      - /var/tmp
      - /opt
    exclusions:
      - /home/*/.cache
      - /var/log/journal
    memory_scan: true
    rootkit_check: true

  quarantine:
    path: /var/lib/lam/quarantine
    max_age: 30d
    encrypt: true

  signatures:
    auto_update: true
    update_interval: 24h
    sources:
      - yara-rules
      - clamav
      - custom
```

### Usage

```bash
# Full system scan
sudo lam-scan --full

# Quick scan of home directory
lam-scan --path /home

# Scan with YARA rules
lam-scan --yara /etc/lam/yara-rules/*.yara

# Quarantine suspicious file
lam-quarantine /path/to/file

# List quarantined items
lam-quarantine --list

# Generate forensic report
lam-report --output /tmp/lam-report-$(date +%F).pdf
```

---

## hermes-self-evolve

### Overview

`hermes-self-evolve` is an autonomous self-evolution framework for Hermes Agent that enables safe, controlled, and auditable self-modification.

### Capabilities

- **Skill Authoring:** Generate and refine SKILL.md files from usage patterns
- **Patch Management:** Apply targeted patches to existing skills
- **Benchmarking:** Evaluate skill quality before deployment
- **Rollback:** Automatic rollback on quality regression
- **Audit Log:** Full evolution history with diff tracking

### Safety Controls

| Control | Implementation |
|---------|----------------|
| Sandboxed testing | New skills tested in isolated environment |
| Quality gates | Benchmark must pass before deployment |
| Rollback capability | Instant rollback to previous version |
| Human review | Optional approval step for critical changes |
| Audit trail | All changes logged with full diff |

### Configuration

```bash
# /etc/hermes-self-evolve/config.yaml
hermes_self_evolve:
  enabled: true
  autonomous: false  # requires human approval
  cron: "0 2 * * *"  # daily at 2 AM

  sandbox:
    enabled: true
    timeout: 300s
    memory_limit: 2G

  quality:
    min_score: 0.85
    benchmark_suite: default

  notifications:
    on_success: log
    on_failure: email+log
    recipients: ["security@zen-suite.local"]

  rollback:
    max_versions: 5
    auto_rollback: true
```

### Usage

```bash
# Check evolution status
hermes-self-evolve status

# Trigger manual evolution cycle
hermes-self-evolve run

# Review pending changes
hermes-self-evolve review --pending

# Approve and deploy
hermes-self-evolve approve --id <patch-id>

# Rollback last change
hermes-self-evolve rollback

# View evolution history
hermes-self-evolve history --limit 20
```

---

*End of Components Reference*
