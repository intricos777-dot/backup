<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Wild Hearts Linux Fix Kit

Complete toolkit for running **WILD HEARTS™** on Linux via Proton. Fixes EA App issues, performance problems, and provides diagnostic tools.

## Status

| | |
|---|---|
| **ProtonDB Rating** | Silver (~320 reports) |
| **Solo Play** | Working |
| **Online Co-op** | Broken (EAC not opted-in) |
| **Last Verified** | August 2026 |
| **Game Status** | Maintenance mode (no updates since 2024) |

## Quick Start

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/wildhearts-linux-fixes.git
cd wildhearts-linux-fixes

# Make scripts executable
chmod +x scripts/*.sh

# Run all fixes at once
./scripts/install-all-fixes.sh

# Or run individual fixes
./scripts/ea-fix.sh           # Fix EA App issues
./scripts/perf-fix.sh auto    # Optimize performance
./scripts/diagnose.sh         # Run diagnostics
```

## What This Fixes

### EA App Issues
- Stale EA processes causing launch failures
- EA App authentication loops
- EA App cache corruption
- First-launch EA App installation problems

### Performance Issues  
- EA overlay performance hit (15-30% FPS loss)
- Shader compilation stuttering
- DXVK async shader compilation
- Nvidia DLSS/NVAPI support
- AMD FSR support
- Optimal launch options generation

### Configuration
- DXVK config (async, low latency)
- VKD3D config (DX12 translation)
- Registry overrides
- Profile-based optimization (low/mid/high/auto)

## Scripts

| Script | Description |
|--------|-------------|
| `install-all-fixes.sh` | Apply ALL fixes in one shot |
| `ea-fix.sh` | Fix EA App issues only |
| `perf-fix.sh [profile]` | Performance optimization |
| `diagnose.sh` | Full system diagnostic |
| `wh-launch.sh` | Launch game with fixes |

### Profile Options

```bash
./scripts/perf-fix.sh auto    # Auto-detect based on hardware
./scripts/perf-fix.sh low     # Low-end (8GB RAM, older GPU)
./scripts/perf-fix.sh mid     # Mid-range (16GB RAM, RTX 3060/RX 6600)
./scripts/perf-fix.sh high    # High-end (32GB+, RTX 3070+/RX 6700+)
```

## Launch Options

After running the fix scripts, set these launch options in Steam:

**Nvidia:**
```
PROTON_ENABLE_NVAPI=1 DXVK_ENABLE_NVAPI=1 DXVK_ASYNC=1 WINE_FULLSCREEN_FSR=1 WINE_FULLSCREEN_FSR_STRENGTH=3 %command% /WineDetectionEnabled:False
```

**AMD:**
```
RADV_PERFTEST=gpl DXVK_ASYNC=1 WINE_FULLSCREEN_FSR=1 WINE_FULLSCREEN_FSR_STRENGTH=3 %command% /WineDetectionEnabled:False
```

## In-Game Settings

Recommended for Linux/Proton:

| Setting | Value |
|---------|-------|
| Shadows | Low |
| Clouds | Low |
| Foliage | Low |
| Textures | Medium-High |
| Model Quality | Medium |
| FXAA | Enabled |
| DOF | Enabled |
| Everything else | Medium |

## First Launch

1. Run `./scripts/install-all-fixes.sh`
2. Set the launch options shown above in Steam
3. Click Play in Steam
4. EA App will open - sign in with your EA account
5. After sign-in, the game launches
6. Let it idle at the title screen for 10 minutes (shader compilation)
7. Configure graphics settings in-game

## Known Limitations

- **Online co-op is broken** - EA/Koei Tecmo have not enabled EasyAntiCheat for Linux
- **EA App required** - One-time sign-in on first launch
- **Performance ~10-15% below Windows** - Expected Proton overhead
- **Intro videos may crash** - Use Proton Experimental, skip with keypress
- **Game in maintenance mode** - No updates expected

## Troubleshooting

See [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for detailed troubleshooting.

### Quick Fixes

```bash
# Kill stale EA processes
pkill -9 -f EADesktop && pkill -9 -f EABackgroundService

# Clear EA cache
rm -rf ~/.local/share/Steam/steamapps/compatdata/1938010/pfx/drive_c/users/steamuser/AppData/Local/EADesktop

# Delete prefix (LAST RESORT - may trigger 24h EA lockout)
rm -rf ~/.local/share/Steam/steamapps/compatdata/1938010

# Run diagnostics
./scripts/diagnose.sh
```

## Save Data

Saves are stored in:
```
~/.local/share/Steam/steamapps/compatdata/1938010/pfx/drive_c/users/steamuser/Documents/WILD HEARTS/
```

Backup:
```bash
cp -r ~/.local/share/Steam/steamapps/compatdata/1938010/pfx/drive_c/users/steamuser/Documents/WILD\ HEARTS/ ~/wh_saves_backup/
```

## Requirements

- Linux (Arch, Fedora, Ubuntu, etc.)
- Steam installed
- Wild Hearts purchased and installed via Steam
- Proton Experimental or Proton 9.0-3+
- Nvidia 535+ or Mesa 23.0+ drivers
- Vulkan support

## Contributing

Contributions welcome! Please see [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md) for current issues.

## License

MIT License - See [LICENSE](LICENSE)

## Credits

- ProtonDB community reports
- Valve for Proton
- GloriousEggroll for GE-Proton
- CanIPlayOnLinux compatibility data
