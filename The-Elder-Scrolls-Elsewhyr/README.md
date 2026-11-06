<!-- Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work -->
# The Elder Scrolls: Elsewhyr
*Elsweyr and Black Marsh worldspaces for Skyrim Special Edition*

---

## Overview

This project creates two full province worldspaces — **Elsweyr** (Khajiit homeland) and **Black Marsh** (Argonian homeland) — for Skyrim SE, connected by a boat fast-travel system. Everything is procedurally generated from heightmaps up, with custom Khajiit/Argonian architecture derived from vanilla assets.

## Features

- **Two complete worldspaces**: 450×380km Elsweyr, 520×480km Black Marsh
- **Procedural terrain** with biome-appropriate erosion (deserts, jungles, swamps, mires)
- **Custom architecture**: Anequina desert style, Pellitine jungle style, Xanmeer pyramids, Hist groves
- **Boat travel system**: 4 routes connecting major ports with quest-gated unlocks
- **Navmesh & LOD**: Full CK-compatible navmesh and distant LOD generation
- **Vanilla asset reuse**: Extracts and remixes Morrowind/Oblivion/Skyrim assets

## Quick Start

```bash
# Clone
git clone https://github.com/Living-Sin/The-Elder-Scrolls-Elsewhyr
cd The-Elder-Scrolls-Elsewhyr

# Generate heightmaps (no game required)
python3 tools/heightmap_gen/generate.py --province both --output worldspaces --seed 42

# Extract vanilla assets (requires game installs)
python3 tools/asset_extractor/extract.py "/path/to/Skyrim Special Edition" -o extracted_assets

# Generate custom assets (requires Blender)
blender --background --python tools/asset_generator/generate.py --output generated_assets

# Build navmesh
python3 tools/navmesh_gen/generate.py --heightmap worldspaces/elsweyr/elsweyr_heightmap.npy --output navmesh/elsweyr

# Build LODs
python3 tools/lod_gen/generate.py elsweyr --heightmap worldspaces/elsweyr/elsweyr_heightmap.npy --asset-manifest generated_assets/asset_manifest.json --output lods/elsweyr

# Build worldspace ESP (requires Creation Kit)
python3 tools/worldspace_builder/build.py elsweyr --heightmap worldspaces/elsweyr/elsweyr_heightmap.npy --config worldspaces/elsweyr/elsweyr_worldspace.json --output Elsweyr.esp
```

## Repository Structure

```
The-Elder-Scrolls-Elsewhyr/
├── .github/workflows/          # CI/CD pipeline
├── docs/                       # Design docs, biome specs, lore notes
├── tools/
│   ├── asset_extractor/        # BSA/BA2 extraction from vanilla games
│   ├── heightmap_gen/          # Procedural terrain with biomes & erosion
│   ├── asset_generator/        # Blender scripts for Khajiit/Argonian architecture
│   ├── worldspace_builder/     # CK ESP/ESM generation
│   ├── navmesh_gen/            # Recast/Detour navmesh generation
│   ├── lod_gen/                # Terrain/object/distant LOD generation
│   └── boat_travel/            # Papyrus scripts + Scaleform UI
├── worldspaces/
│   ├── elsweyr/                # Generated: heightmaps, biome maps, worldspace JSON
│   └── blackmarsh/
├── extracted_assets/           # Vanilla assets (gitignored)
├── generated_assets/           # Custom .nif/.dds (gitignored, use Git LFS)
├── lods/                       # LOD output (gitignored)
├── navmesh/                    # Navmesh tiles (gitignored)
└── scripts/                    # Compiled .pex scripts for CK
```

## Requirements

- **Python 3.11+** with: `numpy`, `pillow`, `scipy`, `noise`, `psutil`
- **Blender 4.0+** for asset generation
- **Skyrim SE** + **Creation Kit** for worldspace compilation
- **SKSE64** + **Address Library** for runtime scripts

## Biome Design

### Elsweyr
| Biome | Region | Height Range | Key Features |
|-------|--------|--------------|--------------|
| Anequina Desert | North | 150-300m | Sand dunes, sandstone mesas, oases |
| Pellitine Jungle | South | 50-150m | Dense canopy, rivers, ruins |
| River Niiben Basin | Central | 0-50m | Floodplains, rice paddies, trade routes |
| Khajiit Homelands | West | 200-400m | Stepped cities, moon-sugar plantations |
| Coastal Marsh | East | 0-30m | Mangroves, tidal flats, smugglers' coves |

### Black Marsh
| Biome | Region | Height Range | Key Features |
|-------|--------|--------------|--------------|
| Deep Mire | Central | 50-150m | Quicksand, giant fungi, Hist roots |
| Hist Heartland | North | 80-200m | Ancient Xanmeers, sap pools |
| Coastal Swamp | West | 0-50m | Tidal channels, Argonian villages |
| Xanmeer Ruins | Scattered | 300-500m | Stepped pyramids, glowing apertures |
| Inner Swamp | East | 30-100m | Labyrinthine waterways, predators |

## Boat Travel Routes

| Route | Departure | Arrival | Time | Cost | Quest Lock |
|-------|-----------|---------|------|------|------------|
| Topal Bay Crossing | Senchal | Lilmoth | 8h | 75g | None |
| Niiben River Run | Riverhold | Gideon | 12h | 100g | Trade Agreement |
| Coastal Smuggler's Run | Dune | Blackrose | 10h | 90g | None |
| Shadowscale Passage | Corinthe | Stormhold | 14h | 120g | Shadowscales Alliance |

## Development Roadmap

### Phase 1: Foundation (Weeks 1-4)
- [x] Heightmap generation with biomes
- [x] Asset extraction pipeline
- [x] Worldspace builder skeleton
- [ ] Navmesh generation
- [ ] Basic LOD generation

### Phase 2: Architecture (Weeks 5-12)
- [ ] Khajiit building generator (3 styles)
- [ ] Argonian structure generator (3 styles)
- [ ] PBR texture pipeline
- [ ] Asset manifest & LOD scripts

### Phase 3: World Building (Weeks 13-26)
- [ ] Major city layouts (Riverhold, Orcrest, Senchal, Gideon, Stormhold, Blackrose)
- [ ] Dungeon/ruin generation
- [ ] Flora/fauna placement
- [ ] Encounter zones & leveled lists

### Phase 4: Systems (Weeks 27-36)
- [ ] Boat travel UI & scripts
- [ ] Quest framework for route unlocks
- [ ] Climate & weather system
- [ ] Economic zones & trade

### Phase 5: Polish (Weeks 37-52)
- [ ] Navmesh refinement
- [ ] LOD optimization
- [ ] Performance testing
- [ ] Lore integration & books
- [ ] Release packaging

## Contributing

See [CONTRIBUTING.md](docs/CONTRIBUTING.md) for guidelines on:
- Asset naming conventions
- Biome parameter tuning
- Papyrus script standards
- LOD budget limits

## License

MIT License — see [LICENSE](LICENSE) for details.

Bethesda assets remain property of ZeniMax/Bethesda. This project only provides tools to extract and remix them; no vanilla assets are distributed.

## Credits

- **Living_Sin** — Project lead, pipeline architecture
- **Beyond Skyrim Team** — Reference for province design
- **Tamriel Rebuilt** — Inspiration for procedural approach
- **Skyrim Modding Community** — Tools (xEdit, NifSkope, Blender NIF plugins)

---

*"The moons guide our path, the Hist remembers our roots."*  
— Khajiit & Argonian proverb