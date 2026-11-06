#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
LOD (Level of Detail) Generator for Skyrim SE Worldspaces
Generates distant terrain meshes, textures, and object LODs.
"""

import numpy as np
from PIL import Image
from pathlib import Path
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional
import logging
import struct
import subprocess
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── LOD Configuration ──────────────────────────────────────────
@dataclass
class LODConfig:
    # Terrain LOD
    terrain_lod_levels: int = 4
    base_resolution: int = 32  # 32x32 quads per cell at LOD 0
    reduction_factor: float = 0.5  # Each level halves resolution
    
    # Object LOD
    object_lod_distance: float = 5000.0  # Units
    object_lod_levels: int = 3
    
    # Texture LOD
    texture_atlas_size: int = 4096
    texture_compression: str = "BC7"  # BC7 for Skyrim SE
    
    # Distant LOD (Land LOD)
    distant_lod_size: int = 32  # 32x32 cells per distant LOD texture
    distant_lod_levels: int = 8

# ─── Terrain LOD Generator ──────────────────────────────────────
class TerrainLODGenerator:
    def __init__(self, heightmap: np.ndarray, config: LODConfig):
        self.heightmap = heightmap
        self.config = config
        self.h, self.w = heightmap.shape
    
    def generate_all_lods(self, output_dir: Path):
        """Generate all LOD levels for terrain."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        current_hm = self.heightmap
        
        for level in range(self.config.terrain_lod_levels):
            level_dir = output_dir / f"terrain_lod_{level}"
            level_dir.mkdir(exist_ok=True)
            
            # Calculate resolution for this level
            resolution = int(self.config.base_resolution * (self.config.reduction_factor ** level))
            
            # Generate LOD mesh
            mesh = self._generate_lod_mesh(current_hm, resolution, level)
            self._export_nif(mesh, level_dir / f"terrain_lod_{level}.nif")
            
            # Generate LOD texture (normal map for lighting)
            normal_map = self._generate_normal_map(current_hm)
            normal_map.save(level_dir / f"terrain_lod_{level}_n.dds")
            
            # Downsample for next level
            if level < self.config.terrain_lod_levels - 1:
                current_hm = self._downsample_heightmap(current_hm)
    
    def _generate_lod_mesh(self, heightmap: np.ndarray, resolution: int, level: int) -> Dict:
        """Generate low-poly terrain mesh."""
        h, w = heightmap.shape
        step_y = max(1, h // resolution)
        step_x = max(1, w // resolution)
        
        vertices = []
        triangles = []
        uvs = []
        
        for gy in range(0, h - step_y, step_y):
            for gx in range(0, w - step_x, step_x):
                # 4 corners of quad
                v0 = [gx * (4096.0 / w), gy * (4096.0 / h), heightmap[gy, gx] * 8000.0]
                v1 = [min(gx + step_x, w-1) * (4096.0 / w), gy * (4096.0 / h), 
                      heightmap[gy, min(gx + step_x, w-1)] * 8000.0]
                v2 = [gx * (4096.0 / w), min(gy + step_y, h-1) * (4096.0 / h), 
                      heightmap[min(gy + step_y, h-1), gx] * 8000.0]
                v3 = [min(gx + step_x, w-1) * (4096.0 / w), min(gy + step_y, h-1) * (4096.0 / h),
                      heightmap[min(gy + step_y, h-1), min(gx + step_x, w-1)] * 8000.0]
                
                base_idx = len(vertices)
                vertices.extend([v0, v1, v2, v3])
                uvs.extend([[0,0], [1,0], [0,1], [1,1]])
                triangles.extend([[base_idx, base_idx+1, base_idx+2], 
                                 [base_idx+1, base_idx+3, base_idx+2]])
        
        return {"vertices": np.array(vertices), "triangles": np.array(triangles), "uvs": np.array(uvs)}
    
    def _generate_normal_map(self, heightmap: np.ndarray) -> Image.Image:
        """Generate normal map from heightmap."""
        dy, dx = np.gradient(heightmap.astype(np.float32))
        dz = np.ones_like(heightmap) * 1.0
        norm = np.sqrt(dx*dx + dy*dy + dz*dz)
        dx /= norm; dy /= norm; dz /= norm
        
        # Convert to 0-255
        normal_map = np.zeros((heightmap.shape[0], heightmap.shape[1], 3), dtype=np.uint8)
        normal_map[..., 0] = ((dx + 1) * 127.5).astype(np.uint8)
        normal_map[..., 1] = ((dy + 1) * 127.5).astype(np.uint8)
        normal_map[..., 2] = ((dz + 1) * 127.5).astype(np.uint8)
        
        return Image.fromarray(normal_map)
    
    def _downsample_heightmap(self, hm: np.ndarray) -> np.ndarray:
        """Downsample heightmap by 2x."""
        from scipy.ndimage import zoom
        return zoom(hm, 0.5, order=1)
    
    def _export_nif(self, mesh: Dict, path: Path):
        """Export mesh as Skyrim NIF (simplified)."""
        # In practice, use pyffi or niftools
        # Here we export a simple format for conversion
        data = {
            "version": "Skyrim SE",
            "vertices": mesh["vertices"].tolist(),
            "triangles": mesh["triangles"].tolist(),
            "uvs": mesh["uvs"].tolist()
        }
        with open(path.with_suffix('.json'), 'w') as f:
            json.dump(data, f)

# ─── Object LOD Generator ───────────────────────────────────────
class ObjectLODGenerator:
    def __init__(self, asset_manifest: Path, config: LODConfig):
        with open(asset_manifest) as f:
            self.assets = json.load(f)
        self.config = config
    
    def generate_object_lods(self, output_dir: Path):
        """Generate LOD models for all assets."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for category in ["khajiit", "argonian"]:
            for asset in self.assets.get(category, []):
                self._generate_asset_lods(asset, output_dir / category)
    
    def _generate_asset_lods(self, asset: Dict, output_dir: Path):
        """Generate LODs for single asset."""
        # This would use Blender's decimate modifier
        # Placeholder for Blender script generation
        blender_script = f"""
import bpy
import os

# Load asset
bpy.ops.import_scene.gltf(filepath="{asset['file']}")

# Select mesh objects
for obj in bpy.context.selected_objects:
    if obj.type == 'MESH':
        # LOD 0 (original)
        bpy.ops.export_scene.gltf(filepath=os.path.join("{output_dir}", "{asset['file']}_lod0.glb"))
        
        # LOD 1 (50% triangles)
        mod = obj.modifiers.new("Decimate", 'DECIMATE')
        mod.ratio = 0.5
        bpy.ops.object.modifier_apply(modifier="Decimate")
        bpy.ops.export_scene.gltf(filepath=os.path.join("{output_dir}", "{asset['file']}_lod1.glb"))
        
        # LOD 2 (25% triangles)
        mod = obj.modifiers.new("Decimate", 'DECIMATE')
        mod.ratio = 0.5
        bpy.ops.object.modifier_apply(modifier="Decimate")
        bpy.ops.export_scene.gltf(filepath=os.path.join("{output_dir}", "{asset['file']}_lod2.glb"))
"""
        script_path = output_dir / f"generate_{Path(asset['file']).stem}_lods.py"
        script_path.write_text(blender_script)
        logger.info(f"Generated Blender LOD script: {script_path}")

# ─── Distant LOD Generator ──────────────────────────────────────
class DistantLODGenerator:
    """Generate distant terrain LOD (like Skyrim's .btr files)."""
    
    def __init__(self, heightmap: np.ndarray, config: LODConfig):
        self.heightmap = heightmap
        self.config = config
    
    def generate_distant_lod(self, output_dir: Path):
        """Generate distant LOD textures and quad tree."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create quad tree of LOD textures
        self._build_quad_tree(output_dir, 0, 0, self.heightmap.shape[1], self.heightmap.shape[0], 0)
        
        # Generate combined atlas
        self._generate_atlas(output_dir)
    
    def _build_quad_tree(self, output_dir: Path, x: int, y: int, w: int, h: int, level: int):
        """Recursively build quad tree."""
        if level >= self.config.distant_lod_levels or w < 32 or h < 32:
            return
        
        # Extract region
        region = self.heightmap[y:y+h, x:x+w]
        
        # Generate LOD texture
        lod_texture = self._create_lod_texture(region)
        lod_path = output_dir / f"distant_lod_{level}_{x}_{y}.dds"
        lod_texture.save(lod_path)
        
        # Recurse
        hw, hh = w // 2, h // 2
        self._build_quad_tree(output_dir, x, y, hw, hh, level + 1)
        self._build_quad_tree(output_dir, x + hw, y, hw, hh, level + 1)
        self._build_quad_tree(output_dir, x, y + hh, hw, hh, level + 1)
        self._build_quad_tree(output_dir, x + hw, y + hh, hw, hh, level + 1)
    
    def _create_lod_texture(self, region: np.ndarray) -> Image.Image:
        """Create single LOD texture from heightmap region."""
        # Normalize and create RGB texture encoding height
        normalized = (region - region.min()) / (region.max() - region.min() + 1e-6)
        rgb = np.zeros((region.shape[0], region.shape[1], 3), dtype=np.uint8)
        # Encode height in RGB (16-bit precision across channels)
        height_16 = (normalized * 65535).astype(np.uint16)
        rgb[..., 0] = (height_16 >> 8).astype(np.uint8)
        rgb[..., 1] = (height_16 & 0xFF).astype(np.uint8)
        rgb[..., 2] = 0  # Unused
        return Image.fromarray(rgb)
    
    def _generate_atlas(self, output_dir: Path):
        """Combine LOD textures into atlas."""
        # Skyrim uses specific atlas format
        logger.info("Distant LOD atlas generation - use CK for final compilation")

# ─── Main Pipeline ──────────────────────────────────────────────
def generate_all_lods(province: str, heightmap_path: Path, biome_map_path: Path, 
                       asset_manifest: Path, output_dir: Path):
    """Run complete LOD generation pipeline."""
    logger.info(f"Generating LODs for {province}...")
    
    heightmap = np.load(heightmap_path)
    biome_map = np.load(biome_map_path)
    config = LODConfig()
    
    output_dir = Path(output_dir) / province
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Terrain LOD
    logger.info("Generating terrain LODs...")
    terrain_lod = TerrainLODGenerator(heightmap, config)
    terrain_lod.generate_all_lods(output_dir / "terrain")
    
    # 2. Object LOD
    logger.info("Generating object LOD scripts...")
    object_lod = ObjectLODGenerator(asset_manifest, config)
    object_lod.generate_object_lods(output_dir / "objects")
    
    # 3. Distant LOD
    logger.info("Generating distant LOD...")
    distant_lod = DistantLODGenerator(heightmap, config)
    distant_lod.generate_distant_lod(output_dir / "distant")
    
    # 4. Generate LOD settings file for CK
    lod_settings = {
        "province": province,
        "terrain_lod_levels": config.terrain_lod_levels,
        "object_lod_distance": config.object_lod_distance,
        "distant_lod_levels": config.distant_lod_levels,
        "texture_compression": config.texture_compression
    }
    with open(output_dir / "lod_settings.json", 'w') as f:
        json.dump(lod_settings, f, indent=2)
    
    logger.info(f"LOD generation complete for {province}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Generate LODs for Skyrim SE worldspace")
    parser.add_argument("province", choices=["elsweyr", "blackmarsh"])
    parser.add_argument("--heightmap", required=True)
    parser.add_argument("--biome-map", required=True)
    parser.add_argument("--asset-manifest", required=True)
    parser.add_argument("--output", default="./lod_output")
    args = parser.parse_args()
    
    generate_all_lods(args.province, Path(args.heightmap), Path(args.biome_map),
                       Path(args.asset_manifest), Path(args.output))


if __name__ == "__main__":
    main()