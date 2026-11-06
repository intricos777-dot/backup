<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Kali Zen Suite
Custom Kali Linux live ISO with Zen kernel + Zen Suite tooling.

## Prerequisites
Build on **Kali Linux** or **Debian 12+** with:
```bash
sudo -S -p '' apt update && sudo -S -p '' apt install -y live-build git
```

## Build
```bash
sudo -S -p '' bash build/build.sh
```

## Output
Built ISO lands in `build/`.

## Flash
```bash
sudo -S -p '' balena-etcher build/*.iso
```

## Credits
See `CREDITS.md`.
