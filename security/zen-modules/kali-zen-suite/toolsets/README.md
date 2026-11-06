<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Kali Zen Suite — Toolset Overlay
Custom toolset integrations for Kali Linux live ISOs.

## Contents
- `toolsets/` — curated tool categories and install lists
- `repos/` — custom repository definitions for Kali

## Integration
These toolsets extend the base Kali toolset with BDE security,
biometrics, and custom Living Sin tooling.

## Build
```bash
sudo -S -p '' bash build/build.sh
```

## Notes
- Requires live-build and Kali rootfs
- Custom repos are merged into chroot
