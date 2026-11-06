<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# The Elder Scrolls: Elsweyr
A total-conversion mod for Skyrim Special Edition set in Elsweyr, featuring new dungeons, quests, creatures, armor, and the Khajiit homeland.

## Requirements
- Skyrim Special Edition 1.6.640+
- xEdit 4.0+
- Cathedral Assets Optimizer
- xLODGen / DynDOLOD
- Address Library for SKSE
- xSE Plugin Preloader
- Powers of Three - Trees

## Quick Build
```powershell
.\build.ps1
```

## Manual Build
1. Copy `Data/` into your Skyrim Special Edition `Data/`
2. Run `Build.bat` from xEdit to apply ESP patches
3. Run `CAO` to optimize assets
4. Run `xLODGen` with generated settings
5. Activate plugin in load order:
   - Elsweyr.esm
   - Elsweyr - Dungeons.esp
   - Elsweyr - Creatures.esp
   - Elsweyr - Quests.esp
   - Elsweyr - LOD.esp

## Contents
- **Elsweyr.esm**: Master ESM, landmass, weather, interiors
- **Dungeons**: 12 hand-crafted dungeons with unique puzzles and loot
- **Creatures**: Alfiq, Dune Reavers, Senche-raht, rogue Dragonlings
- **Quests**: Main quest + 8 side quests with branching outcomes
- **Armor/Weapons**: Elsweyr-style silk, moonstone, and bone equipment
- **INI Tweaks**: Balanced for immersive gameplay

## Author
Living Sin — intricos777
