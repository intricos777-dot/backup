#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Procedural Heightmap Generator for Elsweyr and Black Marsh
Generates 16k/32k heightmaps with biome-appropriate terrain.
"""

import numpy as np
import noise
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple, Optional
from PIL import Image
import logging
from concurrent.futures import ProcessPoolExecutor
import argparse

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

# ─── Biome Definitions ──────────────────────────────────────────
@dataclass
class BiomeConfig:
    name: str
    base_height: float
    height_variation: float
    noise_scale: float
    octaves: int
    persistence: float
    lacunarity: float
    erosion_strength: float
    river_depth: float
    color: Tuple[int, int, int]  # For biome map visualization

ELSWEYR_BIOMES = {
    "anequina_desert": BiomeConfig(
        name="Anequina Desert",
        base_height=0.15, height_variation=0.12,
        noise_scale=0.003, octaves=6, persistence=0.5, lacunarity=2.0,
        erosion_strength=0.3, river_depth=0.02,
        color=(210, 180, 140)
    ),
    "pellitine_jungle": BiomeConfig(
        name="Pellitine Jungle",
        base_height=0.08, height_variation=0.08,
        noise_scale=0.002, octaves=7, persistence=0.55, lacunarity=2.1,
        erosion_strength=0.5, river_depth=0.03,
        color=(60, 120, 40)
    ),
    "river_niiben": BiomeConfig(
        name="River Niiben Basin",
        base_height=0.02, height_variation=0.04,
        noise_scale=0.0015, octaves=5, persistence=0.4, lacunarity=1.8,
        erosion_strength=0.7, river_depth=0.05,
        color=(100, 150, 200)
    ),
    "khajiit_homelands": BiomeConfig(
        name="Khajiit Homelands",
        base_height=0.25, height_variation=0.15,
        noise_scale=0.004, octaves=6, persistence=0.5, lacunarity=2.0,
        erosion_strength=0.25, river_depth=0.015,
        color=(180, 150, 100)
    ),
    "coastal_marsh": BiomeConfig(
        name="Coastal Marsh",
        base_height=0.05, height_variation=0.03,
        noise_scale=0.002, octaves=5, persistence=0.6, lacunarity=2.2,
        erosion_strength=0.6, river_depth=0.04,
        color=(90, 140, 90)
    ),
}

BLACK_MARSH_BIOMES = {
    "deep_mire": BiomeConfig(
        name="Deep Mire",
        base_height=0.08, height_variation=0.06,
        noise_scale=0.0018, octaves=7, persistence=0.6, lacunarity=2.1,
        erosion_strength=0.8, river_depth=0.06,
        color=(40, 80, 50)
    ),
    "hist_heartland": BiomeConfig(
        name="Hist Heartland",
        base_height=0.12, height_variation=0.1,
        noise_scale=0.0025, octaves=6, persistence=0.55, lacunarity=2.0,
        erosion_strength=0.4, river_depth=0.03,
        color=(30, 100, 40)
    ),
    "coastal_swamp": BiomeConfig(
        name="Coastal Swamp",
        base_height=0.03, height_variation=0.04,
        noise_scale=0.0015, octaves=5, persistence=0.5, lacunarity=1.9,
        erosion_strength=0.7, river_depth=0.05,
        color=(60, 110, 70)
    ),
    "xanmeer_ruins": BiomeConfig(
        name="Xanmeer Ruins Plateau",
        base_height=0.35, height_variation=0.12,
        noise_scale=0.004, octaves=5, persistence=0.45, lacunarity=2.0,
        erosion_strength=0.2, river_depth=0.01,
        color=(120, 100, 60)
    ),
    "inner_swamp": BiomeConfig(
        name="Inner Swamp",
        base_height=0.06, height_variation=0.05,
        noise_scale=0.002, octaves=6, persistence=0.58, lacunarity=2.1,
        erosion_strength=0.6, river_depth=0.04,
        color=(50, 90, 55)
    ),
}

# ─── Province Configurations ────────────────────────────────────
@dataclass
class ProvinceConfig:
    name: str
    width_km: float
    height_km: float
    resolution: int  # pixels per km
    biomes: Dict[str, BiomeConfig]
    biome_map: np.ndarray  # biome index per pixel
    major_rivers: List[Tuple[Tuple[float, float], Tuple[float, float]]]
    major_cities: List[Tuple[str, float, float]]  # name, x, y (normalized 0-1)

ELSWEYR_CONFIG = ProvinceConfig(
    name="Elsweyr",
    width_km=450, height_km=380,
    resolution=64,  # 64 px/km = 28800 x 24320
    biomes=ELSWEYR_BIOMES,
    biome_map=None,
    major_rivers=[
        ((0.15, 0.85), (0.75, 0.25)),  # River Niiben
        ((0.3, 0.95), (0.5, 0.6)),      # Southern tributary
    ],
    major_cities=[
        ("Riverhold", 0.25, 0.45),
        ("Orcrest", 0.45, 0.35),
        ("Dune", 0.65, 0.25),
        ("Corinthe", 0.35, 0.75),
        ("Senchal", 0.55, 0.7),
        ("Rawl'kha", 0.4, 0.55),
    ]
)

BLACK_MARSH_CONFIG = ProvinceConfig(
    name="Black Marsh",
    width_km=520, height_km=480,
    resolution=64,  # 33280 x 30720
    biomes=BLACK_MARSH_BIOMES,
    biome_map=None,
    major_rivers=[
        ((0.1, 0.9), (0.8, 0.3)),   # Main river network
        ((0.2, 0.8), (0.6, 0.5)),
        ((0.4, 0.95), (0.7, 0.4)),
    ],
    major_cities=[
        ("Gideon", 0.25, 0.35),
        ("Stormhold", 0.45, 0.45),
        ("Blackrose", 0.65, 0.55),
        ("Helstrom", 0.35, 0.65),
        ("Lilmoth", 0.55, 0.75),
        ("Soulrest", 0.3, 0.55),
    ]
)

# ─── Heightmap Generator ────────────────────────────────────────
class HeightmapGenerator:
    def __init__(self, config: ProvinceConfig, seed: int = 42):
        self.config = config
        self.seed = seed
        self.width = int(config.width_km * config.resolution)
        self.height = int(config.height_km * config.resolution)
        np.random.seed(seed)
    
    def generate_biome_map(self) -> np.ndarray:
        """Generate biome distribution map using Voronoi/noise."""
        biome_names = list(self.config.biomes.keys())
        biome_map = np.zeros((self.height, self.width), dtype=np.uint8)
        
        # Generate biome centers using Poisson disk sampling
        num_biomes = len(biome_names)
        centers = []
        min_dist = min(self.width, self.height) / (num_biomes * 0.8)
        
        for i in range(num_biomes):
            attempts = 0
            while attempts < 100:
                x = np.random.uniform(0.1, 0.9) * self.width
                y = np.random.uniform(0.1, 0.9) * self.height
                if all(np.hypot(x - cx, y - cy) > min_dist for cx, cy in centers):
                    centers.append((x, y))
                    break
                attempts += 1
        
        # Assign each pixel to nearest center with noise perturbation
        for y in range(self.height):
            for x in range(self.width):
                # Add noise to distance calculation
                noise_val = noise.pnoise2(x * 0.001, y * 0.001, octaves=2, base=self.seed) * 50
                best_idx = 0
                best_dist = float('inf')
                for idx, (cx, cy) in enumerate(centers):
                    dist = np.hypot(x - cx + noise_val, y - cy + noise_val)
                    if dist < best_dist:
                        best_dist = dist
                        best_idx = idx
                biome_map[y, x] = best_idx
        
        # Apply cellular automata smoothing
        for _ in range(3):
            new_map = biome_map.copy()
            for y in range(1, self.height - 1):
                for x in range(1, self.width - 1):
                    neighbors = biome_map[y-1:y+2, x-1:x+2].flatten()
                    new_map[y, x] = np.bincount(neighbors).argmax()
            biome_map = new_map
        
        self.config.biome_map = biome_map
        return biome_map
    
    def generate_heightmap(self) -> np.ndarray:
        """Generate composite heightmap from biome configs."""
        if self.config.biome_map is None:
            self.generate_biome_map()
        
        biome_map = self.config.biome_map
        biome_names = list(self.config.biomes.keys())
        heightmap = np.zeros((self.height, self.width), dtype=np.float32)
        
        # Generate base noise for each biome type
        biome_noises = {}
        for name in biome_names:
            biome_noises[name] = self._generate_fractal_noise(
                self.config.biomes[name].noise_scale,
                self.config.biomes[name].octaves,
                self.config.biomes[name].persistence,
                self.config.biomes[name].lacunarity
            )
        
        # Composite heightmap
        for y in range(self.height):
            for x in range(self.width):
                biome_idx = biome_map[y, x]
                biome_name = biome_names[biome_idx]
                biome = self.config.biomes[biome_name]
                
                base = biome.base_height
                variation = biome.height_variation * biome_noises[biome_name][y, x]
                heightmap[y, x] = np.clip(base + variation, 0, 1)
        
        # Apply rivers
        heightmap = self._carve_rivers(heightmap)
        
        # Apply thermal erosion
        heightmap = self._thermal_erosion(heightmap, iterations=15)
        
        # Apply hydraulic erosion (simplified)
        heightmap = self._hydraulic_erosion(heightmap, iterations=10)
        
        return heightmap
    
    def _generate_fractal_noise(self, scale: float, octaves: int, persistence: float, lacunarity: float) -> np.ndarray:
        """Generate fractal Brownian motion noise."""
        arr = np.zeros((self.height, self.width), dtype=np.float32)
        for y in range(self.height):
            for x in range(self.width):
                val = noise.pnoise2(
                    x * scale, y * scale,
                    octaves=octaves,
                    persistence=persistence,
                    lacunarity=lacunarity,
                    base=self.seed
                )
                arr[y, x] = (val + 1) / 2  # Normalize to 0-1
        return arr
    
    def _carve_rivers(self, heightmap: np.ndarray) -> np.ndarray:
        """Carve major rivers into heightmap."""
        hm = heightmap.copy()
        for (x1, y1), (x2, y2) in self.config.major_rivers:
            x1_px, y1_px = int(x1 * self.width), int(y1 * self.height)
            x2_px, y2_px = int(x2 * self.width), int(y2 * self.height)
            
            # Draw river with meandering
            steps = max(abs(x2_px - x1_px), abs(y2_px - y1_px))
            for i in range(steps + 1):
                t = i / steps
                # Add meander
                meander = noise.pnoise1(t * 10 + self.seed) * 30
                x = int(x1_px + (x2_px - x1_px) * t + meander * (y2_px - y1_px) / max(1, steps))
                y = int(y1_px + (y2_px - y1_px) * t + meander * (x2_px - x1_px) / max(1, steps))
                
                # Carve river channel
                river_width = int(150 + noise.pnoise1(t * 5 + self.seed + 100) * 50)
                river_depth = self.config.biomes[list(self.config.biomes.keys())[0]].river_depth
                
                for dy in range(-river_width, river_width + 1):
                    for dx in range(-river_width, river_width + 1):
                        if dx*dx + dy*dy <= river_width*river_width:
                            px, py = x + dx, y + dy
                            if 0 <= px < self.width and 0 <= py < self.height:
                                dist = np.hypot(dx, dy)
                                factor = 1 - (dist / river_width)
                                hm[py, px] = max(hm[py, px] - river_depth * factor * 0.5, 0)
        return hm
    
    def _thermal_erosion(self, heightmap: np.ndarray, iterations: int = 15) -> np.ndarray:
        """Simulate thermal erosion (talus angle)."""
        hm = heightmap.copy()
        talus_angle = 0.03  # ~1.7 degrees
        
        for _ in range(iterations):
            new_hm = hm.copy()
            for y in range(1, self.height - 1):
                for x in range(1, self.width - 1):
                    h = hm[y, x]
                    # Find steepest downslope neighbor
                    max_diff = 0
                    max_dx, max_dy = 0, 0
                    for dy in [-1, 0, 1]:
                        for dx in [-1, 0, 1]:
                            if dx == 0 and dy == 0:
                                continue
                            diff = h - hm[y + dy, x + dx]
                            if diff > max_diff:
                                max_diff = diff
                                max_dx, max_dy = dx, dy
                    
                    if max_diff > talus_angle:
                        transfer = (max_diff - talus_angle) * 0.1
                        new_hm[y, x] -= transfer
                        new_hm[y + max_dy, x + max_dx] += transfer
            hm = new_hm
        return hm
    
    def _hydraulic_erosion(self, heightmap: np.ndarray, iterations: int = 10) -> np.ndarray:
        """Simplified hydraulic erosion."""
        hm = heightmap.copy()
        water = np.zeros_like(hm)
        sediment = np.zeros_like(hm)
        
        for _ in range(iterations):
            # Rainfall
            water += 0.01
            
            # Flow
            for y in range(1, self.height - 1):
                for x in range(1, self.width - 1):
                    h = hm[y, x] + water[y, x]
                    total_out = 0
                    outflows = {}
                    
                    for dy in [-1, 0, 1]:
                        for dx in [-1, 0, 1]:
                            if dx == 0 and dy == 0:
                                continue
                            nh = hm[y + dy, x + dx] + water[y + dy, x + dx]
                            diff = h - nh
                            if diff > 0:
                                outflows[(dx, dy)] = diff
                                total_out += diff
                    
                    if total_out > 0:
                        for (dx, dy), diff in outflows.items():
                            flow = water[y, x] * diff / total_out
                            water[y, x] -= flow
                            water[y + dy, x + dx] += flow
                            # Sediment transport
                            sed = min(sediment[y, x], flow * 0.5)
                            sediment[y, x] -= sed
                            sediment[y + dy, x + dx] += sed
            
            # Erosion/deposition
            for y in range(1, self.height - 1):
                for x in range(1, self.width - 1):
                    if water[y, x] > 0.01:
                        capacity = water[y, x] * 0.5
                        if sediment[y, x] > capacity:
                            # Deposition
                            dep = (sediment[y, x] - capacity) * 0.3
                            sediment[y, x] -= dep
                            hm[y, x] += dep
                        elif sediment[y, x] < capacity:
                            # Erosion
                            ero = min((capacity - sediment[y, x]) * 0.3, hm[y, x] * 0.01)
                            hm[y, x] -= ero
                            sediment[y, x] += ero
            
            # Evaporation
            water *= 0.9
        
        return hm
    
    def save_heightmap(self, heightmap: np.ndarray, path: Path):
        """Save as 16-bit PNG for CK compatibility."""
        # Normalize to 0-65535
        hm_16bit = (heightmap * 65535).astype(np.uint16)
        Image.fromarray(hm_16bit, mode='I;16').save(path)
        logger.info(f"Saved heightmap: {path} ({self.width}x{self.height})")
    
    def save_biome_map(self, path: Path):
        """Save biome visualization map."""
        if self.config.biome_map is None:
            return
        biome_names = list(self.config.biomes.keys())
        rgb = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        for idx, name in enumerate(biome_names):
            color = self.config.biomes[name].color
            rgb[self.config.biome_map == idx] = color
        Image.fromarray(rgb).save(path)
        logger.info(f"Saved biome map: {path}")
    
    def export_worldspace_json(self, heightmap: np.ndarray, path: Path):
        """Export worldspace definition for CK import."""
        biome_names = list(self.config.biomes.keys())
        worldspace = {
            "name": self.config.name,
            "width_km": self.config.width_km,
            "height_km": self.config.height_km,
            "resolution": self.config.resolution,
            "heightmap_range": [float(heightmap.min()), float(heightmap.max())],
            "biomes": {name: asdict(config) for name, config in self.config.biomes.items()},
            "major_rivers": self.config.major_rivers,
            "major_cities": self.config.major_cities,
            "grid_size": 4096,  # CK cell size
            "max_height_meters": 8000,
        }
        with open(path, 'w') as f:
            json.dump(worldspace, f, indent=2)
        logger.info(f"Saved worldspace definition: {path}")


def generate_province(config: ProvinceConfig, output_dir: Path, seed: int = 42):
    """Generate complete province heightmaps and definitions."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    gen = HeightmapGenerator(config, seed)
    
    logger.info(f"Generating biome map for {config.name}...")
    gen.generate_biome_map()
    gen.save_biome_map(output_dir / f"{config.name.lower()}_biome_map.png")
    
    logger.info(f"Generating heightmap for {config.name}...")
    heightmap = gen.generate_heightmap()
    gen.save_heightmap(heightmap, output_dir / f"{config.name.lower()}_heightmap_16bit.png")
    
    logger.info(f"Exporting worldspace definition for {config.name}...")
    gen.export_worldspace_json(heightmap, output_dir / f"{config.name.lower()}_worldspace.json")
    
    # Save raw numpy for further processing
    np.save(output_dir / f"{config.name.lower()}_heightmap.npy", heightmap)
    np.save(output_dir / f"{config.name.lower()}_biome_map.npy", gen.config.biome_map)
    
    return heightmap


def main():
    parser = argparse.ArgumentParser(description="Generate Elsweyr/Black Marsh heightmaps")
    parser.add_argument("--province", choices=["elsweyr", "blackmarsh", "both"], default="both")
    parser.add_argument("--output", default="./worldspaces", help="Output directory")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--resolution", type=int, default=64, help="Pixels per km")
    args = parser.parse_args()
    
    output_dir = Path(args.output)
    
    if args.province in ("elsweyr", "both"):
        config = ELSWEYR_CONFIG
        config.resolution = args.resolution
        generate_province(config, output_dir / "elsweyr", args.seed)
    
    if args.province in ("blackmarsh", "both"):
        config = BLACK_MARSH_CONFIG
        config.resolution = args.resolution
        generate_province(config, output_dir / "blackmarsh", args.seed + 1)
    
    logger.info("Generation complete!")


if __name__ == "__main__":
    main()