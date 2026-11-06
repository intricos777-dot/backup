<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# Modding Guide

## Ship of Harkinian (OoT MQ)

### Controller Database
`mods/ship-of-harkinian/gamecontrollerdb.txt` - SDL2 GameControllerDB with 600+ mappings.

### Mod Structure
```
mods/ship-of-harkinian/
├── mods/              # Place .pak/.z64 mods here
├── assets/            # Custom textures, models
├── gamecontrollerdb.txt
└── soh                # Binary (built separately)
```

### Launch with Custom Profile
```bash
./soh --profile oot-mq --controller-db ../mods/ship-of-harkinian/gamecontrollerdb.txt
```

## Oblivion (ModOrganizer 2)

> **The MO2, xOBSE and Display-Tweaks sources are no longer in this repository.**
> They were vendored here under an MIT `LICENSE`, which is not compatible with
> the GPL-3.0 (Mod Organizer 2) and GPL-2.0 (xOBSE) licences they carry. They now
> live in the private `intricos777-dot/gaming-unified-mods`, which credits every
> upstream in `THIRD_PARTY_NOTICE.md`. Clone that repo if you need to build them.

### Profile Structure
```
gaming-unified-mods/oblivion/
├── modorganizer/           # MO2 source (GPL-3.0, build separately)
├── Oblivion-Display-Tweaks/
├── Oblivion-AI-Overhaul/
├── xOBSE/                  # OBSE extender (GPL-2.0)
└── plugins.txt             # Load order

gaming-unified/mods/        # what stays here, all original work
├── launchers/
└── ship-of-harkinian/
```

### Building MO2
```bash
git clone https://github.com/intricos777-dot/gaming-unified-mods.git
cd gaming-unified-mods/oblivion/modorganizer
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=Release ..
ninja
sudo ninja install
```

### Launch via Steam Tinker Launch
Uses `oblivion.stl.toml` profile with `MO2_PROFILE=Oblivion-Display-Tweaks`.

## Skyrim Scaffold

Template for new mod projects:
```
mods/skyrim-scaffold/
├── CMakeLists.txt
├── src/
│   ├── papyrus/       # Papyrus scripts
│   └── skse/          # SKSE plugin (C++)
├── data/
│   ├── meshes/
│   ├── textures/
│   └── scripts/
└── build.sh
```

## Adding New Mods

1. Create directory under `mods/<game>/`
2. Add STL profile in `tinkerbench/steam-tinker-config/<game>.stl.toml`
3. Document in this guide
4. Test launch via STL
