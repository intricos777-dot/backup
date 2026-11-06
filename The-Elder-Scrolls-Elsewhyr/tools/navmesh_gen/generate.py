#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Navmesh Generator for Procedural Worldspaces
Generates navigation meshes for CK import using Recast/Detour concepts.
"""

import numpy as np
from pathlib import Path
from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional
import logging
import json
import struct

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── CK Navmesh Format ──────────────────────────────────────────
@dataclass
class NavmeshTile:
    x: int
    y: int
    vertices: np.ndarray  # Nx3
    triangles: np.ndarray  # Mx3 (indices into vertices)
    edges: np.ndarray      # Kx4 (triangle, neighbor, edge_index, flags)
    flags: int = 0

@dataclass
class NavmeshCell:
    grid_x: int
    grid_y: int
    tiles: List[NavmeshTile]
    bounds_min: Tuple[float, float, float]
    bounds_max: Tuple[float, float, float]

# ─── Navmesh Generator ──────────────────────────────────────────
class NavmeshGenerator:
    def __init__(self, heightmap: np.ndarray, biome_map: np.ndarray, 
                 cell_size: float = 4096.0, tile_size: int = 32):
        self.heightmap = heightmap
        self.biome_map = biome_map
        self.cell_size = cell_size
        self.tile_size = tile_size
        self.h, self.w = heightmap.shape
        
        # Navmesh parameters
        self.agent_radius = 30.0
        self.agent_height = 180.0
        self.agent_max_climb = 45.0
        self.agent_max_slope = 45.0  # degrees
        self.region_min_size = 8
        self.region_merge_size = 20
        self.edge_max_len = 12.0
        self.edge_max_error = 1.3
        self.verts_per_poly = 6
        self.detail_sample_dist = 6.0
        self.detail_sample_max_error = 1.0
    
    def generate(self) -> Dict[str, NavmeshCell]:
        """Generate navmesh for entire worldspace."""
        cells = {}
        
        # Calculate grid dimensions
        cells_x = (self.w * (self.cell_size / 100)) // self.cell_size  # approximate
        cells_y = (self.h * (self.cell_size / 100)) // self.cell_size
        
        logger.info(f"Generating navmesh for ~{cells_x}x{cells_y} cells...")
        
        for cx in range(int(cells_x)):
            for cy in range(int(cells_y)):
                cell = self._generate_cell(cx, cy)
                if cell and cell.tiles:
                    cells[f"{cx},{cy}"] = cell
        
        return cells
    
    def _generate_cell(self, cx: int, cy: int) -> Optional[NavmeshCell]:
        """Generate navmesh for a single cell."""
        # Calculate cell bounds in heightmap coordinates
        hm_cells_per_world_cell = self.cell_size / (100000.0 / self.w)  # rough
        x_start = int(cx * hm_cells_per_world_cell)
        x_end = min(int((cx + 1) * hm_cells_per_world_cell), self.w)
        y_start = int(cy * hm_cells_per_world_cell)
        y_end = min(int((cy + 1) * hm_cells_per_world_cell), self.h)
        
        if x_end <= x_start or y_end <= y_start:
            return None
        
        # Extract heightmap region
        region_hm = self.heightmap[y_start:y_end, x_start:x_end]
        region_biome = self.biome_map[y_start:y_end, x_start:x_end]
        
        # Skip if all water/impassable
        if np.mean(region_hm) < 0.01:
            return None
        
        # Generate walkable heightfield
        walkable = self._compute_walkable(region_hm, region_biome)
        
        # Voxelize
        voxel_grid = self._voxelize(walkable)
        
        # Build compact heightfield
        chf = self._build_compact_heightfield(voxel_grid)
        
        # Erode walkable area
        self._erode_walkable_area(chf)
        
        # Build distance field
        self._build_distance_field(chf)
        
        # Build regions
        regions = self._build_regions(chf)
        
        # Build contours
        contours = self._build_contours(chf, regions)
        
        # Build polygons
        polygons = self._build_polygons(contours)
        
        # Create tiles
        tiles = self._create_tiles(polygons, x_start, y_start)
        
        return NavmeshCell(
            grid_x=cx, grid_y=cy,
            tiles=tiles,
            bounds_min=(x_start, y_start, 0),
            bounds_max=(x_end, y_end, 1)
        )
    
    def _compute_walkable(self, heightmap: np.ndarray, biome_map: np.ndarray) -> np.ndarray:
        """Compute walkable areas from heightmap and biome."""
        h, w = heightmap.shape
        walkable = np.ones((h, w), dtype=np.uint8)
        
        # Slope calculation
        for y in range(1, h-1):
            for x in range(1, w-1):
                # Compute gradient
                dx = heightmap[y, x+1] - heightmap[y, x-1]
                dy = heightmap[y+1, x] - heightmap[y-1, x]
                slope = np.degrees(np.arctan(np.sqrt(dx*dx + dy*dy)))
                
                # Too steep
                if slope > self.agent_max_slope:
                    walkable[y, x] = 0
                
                # Water (very low height)
                if heightmap[y, x] < 0.02:
                    walkable[y, x] = 0
                
                # Biome-specific
                biome_idx = biome_map[y, x]
                # Add biome-specific logic here
        
        return walkable
    
    def _voxelize(self, walkable: np.ndarray) -> np.ndarray:
        """Voxelize walkable area."""
        # Simplified - in reality use Recast's rasterization
        h, w = walkable.shape
        cs = self.cell_size / max(w, h)  # voxel size
        voxel_h = int(h / cs)
        voxel_w = int(w / cs)
        voxels = np.zeros((voxel_h, voxel_w), dtype=np.uint8)
        
        # Downsample
        for y in range(voxel_h):
            for x in range(voxel_w):
                y1, y2 = int(y*cs), int((y+1)*cs)
                x1, x2 = int(x*cs), int((x+1)*cs)
                voxels[y, x] = 1 if np.any(walkable[y1:y2, x1:x2] > 0) else 0
        
        return voxels
    
    def _build_compact_heightfield(self, voxels: np.ndarray):
        """Build compact heightfield from voxels."""
        # Placeholder - Recast does this
        return {"voxels": voxels}
    
    def _erode_walkable_area(self, chf):
        """Erode walkable area by agent radius."""
        pass
    
    def _build_distance_field(self, chf):
        """Build distance field for region generation."""
        pass
    
    def _build_regions(self, chf):
        """Build navigation regions."""
        return []
    
    def _build_contours(self, chf, regions):
        """Build contours from regions."""
        return []
    
    def _build_polygons(self, contours):
        """Build navigation polygons from contours."""
        return []
    
    def _create_tiles(self, polygons, x_offset, y_offset) -> List[NavmeshTile]:
        """Create navmesh tiles from polygons."""
        tiles = []
        
        # Group polygons by tile
        tile_dict = {}
        for poly in polygons:
            tx = int((poly.center_x + x_offset) / self.tile_size)
            ty = int((poly.center_y + y_offset) / self.tile_size)
            key = (tx, ty)
            if key not in tile_dict:
                tile_dict[key] = []
            tile_dict[key].append(poly)
        
        for (tx, ty), polys in tile_dict.items():
            # Merge polygons into tile
            vertices = []
            triangles = []
            vert_offset = 0
            
            for poly in polys:
                for v in poly.vertices:
                    vertices.append([v[0], v[1], v[2]])
                for tri in poly.triangles:
                    triangles.append([t + vert_offset for t in tri])
                vert_offset += len(poly.vertices)
            
            tiles.append(NavmeshTile(
                x=tx, y=ty,
                vertices=np.array(vertices, dtype=np.float32),
                triangles=np.array(triangles, dtype=np.uint32)
            ))
        
        return tiles

    def export_ck_format(self, cells: Dict[str, NavmeshCell], output_dir: Path):
        """Export navmesh in CK-compatible format."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for cell_key, cell in cells.items():
            cell_dir = output_dir / f"cell_{cell_key.replace(',', '_')}"
            cell_dir.mkdir(exist_ok=True)
            
            # Export each tile as binary
            for tile in cell.tiles:
                tile_path = cell_dir / f"tile_{tile.x}_{tile.y}.nav"
                self._write_tile_binary(tile, tile_path)
        
        # Export cell index
        index = {
            "version": 1,
            "cell_size": self.cell_size,
            "tile_size": self.tile_size,
            "cells": {
                k: {
                    "grid_x": v.grid_x,
                    "grid_y": v.grid_y,
                    "tile_count": len(v.tiles),
                    "bounds_min": v.bounds_min,
                    "bounds_max": v.bounds_max
                }
                for k, v in cells.items()
            }
        }
        
        with open(output_dir / "navmesh_index.json", 'w') as f:
            json.dump(index, f, indent=2)
        
        logger.info(f"Exported navmesh to {output_dir}")
    
    def _write_tile_binary(self, tile: NavmeshTile, path: Path):
        """Write single tile in binary format."""
        with open(path, 'wb') as f:
            # Header
            f.write(struct.pack('<4sIII', b'NAVM', 1, 
                               len(tile.vertices), len(tile.triangles)))
            
            # Vertices
            for v in tile.vertices:
                f.write(struct.pack('<fff', v[0], v[1], v[2]))
            
            # Triangles
            for t in tile.triangles:
                f.write(struct.pack('<III', t[0], t[1], t[2]))
            
            # Edges (placeholder)
            f.write(struct.pack('<I', 0))


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Generate navmesh for worldspace")
    parser.add_argument("--heightmap", required=True, help="Heightmap .npy file")
    parser.add_argument("--biome-map", required=True, help="Biome map .npy file")
    parser.add_argument("--output", default="./navmesh_output", help="Output directory")
    parser.add_argument("--cell-size", type=float, default=4096.0)
    args = parser.parse_args()
    
    heightmap = np.load(args.heightmap)
    biome_map = np.load(args.biome_map)
    
    gen = NavmeshGenerator(heightmap, biome_map, cell_size=args.cell_size)
    cells = gen.generate()
    gen.export_ck_format(cells, Path(args.output))


if __name__ == "__main__":
    main()