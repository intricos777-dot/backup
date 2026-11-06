#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Worldspace Builder - Converts heightmaps to CK-compatible worldspace definitions
Generates .esp/.esm files using libespm or direct binary format.
"""

import struct
import json
import numpy as np
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Tuple, Optional
import logging
import zlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── ESP/ESM Record Structures ─────────────────────────────────
@dataclass
class ESPHeader:
    magic: bytes = b'TES4'
    version: float = 1.2
    author: str = "The Elder Scrolls Elsewhyr Project"
    description: str = "Elsweyr and Black Marsh Worldspaces"
    num_records: int = 0
    next_object_id: int = 0x01000000

# Record types
RECORD_TYPES = {
    'TES4': b'TES4',      # File header
    'WRLD': b'WRLD',      # Worldspace
    'LAND': b'LAND',      # Land heightmap
    'WLST': b'WLST',      # Worldspace list
    'CELL': b'CELL',      # Cell
    'REFR': b'REFR',      # Reference
    'NAVI': b'NAVI',      # Navmesh
    'PGRT': b'PGRT',      # Procedural grass
    'PGRE': b'PGRE',      # Grass record
}

@dataclass
class WorldspaceRecord:
    editor_id: str
    name: str
    flags: int = 0
    climate: str = "DefaultClimate"
    water_height: float = -1000.0
    default_land_height: float = 0.0
    grid_width: int = 100
    grid_height: int = 100
    cell_size: float = 4096.0  # 4096 units = 1 cell

@dataclass
class LandRecord:
    x: int
    y: int
    height_data: np.ndarray  # 33x33 vertices (32x32 quads)
    vertex_normals: Optional[np.ndarray] = None

# ─── Worldspace Builder ────────────────────────────────────────
class WorldspaceBuilder:
    def __init__(self, province_name: str, heightmap: np.ndarray, config: dict):
        self.province_name = province_name
        self.heightmap = heightmap
        self.config = config
        self.records = []
        self.object_id_counter = 0x01000000
        
        # Worldspace parameters
        self.cell_size = 4096.0
        self.vertices_per_cell = 33  # 32x32 quads
        self.world_width_cells = config.get("width_km", 450) * 1000 / (self.cell_size / 100)  # approximate
        self.world_height_cells = config.get("height_km", 380) * 1000 / (self.cell_size / 100)
        
    def next_object_id(self) -> int:
        oid = self.object_id_counter
        self.object_id_counter += 1
        return oid
    
    def build(self) -> bytes:
        """Build complete ESP file."""
        logger.info(f"Building worldspace for {self.province_name}...")
        
        # 1. TES4 Header
        self._add_tes4_header()
        
        # 2. WRLD Worldspace Record
        self._add_worldspace_record()
        
        # 3. LAND Records (heightmap data)
        self._add_land_records()
        
        # 4. CELL Records
        self._add_cell_records()
        
        # 5. Write to binary
        return self._write_esp()
    
    def _add_tes4_header(self):
        header_data = struct.pack('<4s', b'TES4')
        data = struct.pack('<f', 1.2)  # version
        data += struct.pack('<I', 0)   # author offset (simplified)
        data += struct.pack('<I', 0)   # description offset
        data += struct.pack('<I', 0)   # num records (placeholder)
        data += struct.pack('<I', self.object_id_counter)  # next object id
        self.records.append(('TES4', data))
    
    def _add_worldspace_record(self):
        """Create WRLD record."""
        edid = self.province_name.encode('utf-8') + b'\x00'
        name = self.province_name.encode('utf-8') + b'\x00'
        climate = self.config.get("climate", "DefaultClimate").encode('utf-8') + b'\x00'
        
        data = edid
        data += name
        data += struct.pack('<I', 0)  # flags
        data += climate
        data += struct.pack('<f', self.config.get("water_height", -1000.0))
        data += struct.pack('<f', self.config.get("default_land_height", 0.0))
        data += struct.pack('<I', int(self.config.get("grid_width", 100)))
        data += struct.pack('<I', int(self.config.get("grid_height", 100)))
        data += struct.pack('<f', self.cell_size)
        
        self.records.append(('WRLD', data))
    
    def _add_land_records(self):
        """Generate LAND records from heightmap."""
        hm = self.heightmap
        h, w = hm.shape
        
        # Each cell is 33x33 vertices covering 4096x4096 units
        # Heightmap needs to be sampled at cell resolution
        cells_x = w // 32
        cells_y = h // 32
        
        logger.info(f"Generating {cells_x}x{cells_y} LAND records...")
        
        for cy in range(cells_y):
            for cx in range(cells_x):
                # Extract 33x33 vertex patch
                y_start = cy * 32
                x_start = cx * 32
                y_end = min(y_start + 33, h)
                x_end = min(x_start + 33, w)
                
                patch = hm[y_start:y_end, x_start:x_end]
                
                # Pad if needed
                if patch.shape != (33, 33):
                    padded = np.zeros((33, 33), dtype=np.float32)
                    padded[:patch.shape[0], :patch.shape[1]] = patch
                    patch = padded
                
                # Convert to 16-bit height values (game units)
                height_values = (patch * 65535).astype(np.uint16)
                
                # LAND record data
                data = struct.pack('<ii', cx - cells_x//2, cy - cells_y//2)  # grid coordinates
                data += struct.pack('<I', 0)  # flags
                data += height_values.tobytes()  # 33*33*2 = 2178 bytes
                
                # Vertex normals (optional, 33*33*3*4 = 13068 bytes)
                normals = self._compute_normals(patch)
                data += normals.astype(np.float32).tobytes()
                
                self.records.append(('LAND', data))
    
    def _compute_normals(self, patch: np.ndarray) -> np.ndarray:
        """Compute vertex normals for lighting."""
        normals = np.zeros((33, 33, 3), dtype=np.float32)
        for y in range(33):
            for x in range(33):
                # Sample neighbors
                h = patch[y, x]
                h_left = patch[y, max(0, x-1)]
                h_right = patch[y, min(32, x+1)]
                h_up = patch[max(0, y-1), x]
                h_down = patch[min(32, y+1), x]
                
                # Normal from height differences
                dx = (h_right - h_left) * 0.5
                dy = (h_down - h_up) * 0.5
                n = np.array([-dx, -dy, 1.0])
                n = n / np.linalg.norm(n)
                normals[y, x] = n
        return normals
    
    def _add_cell_records(self):
        """Generate CELL records for each exterior cell."""
        cells_x = int(self.config.get("grid_width", 100))
        cells_y = int(self.config.get("grid_height", 100))
        
        for cy in range(cells_y):
            for cx in range(cells_x):
                cell_x = cx - cells_x // 2
                cell_y = cy - cells_y // 2
                
                # CELL record
                data = struct.pack('<ii', cell_x, cell_y)
                data += struct.pack('<I', 0x00000001)  # exterior cell flag
                data += struct.pack('<I', 0)  # lighting template (0 = none)
                data += struct.pack('<I', 0)  # water height offset
                
                self.records.append(('CELL', data))
    
    def _write_esp(self) -> bytes:
        """Write all records to ESP binary format."""
        output = bytearray()
        
        # File header
        output += b'TES4'
        output += struct.pack('<I', 0)  # header size placeholder
        
        # Write each record
        for record_type, record_data in self.records:
            output += record_type
            output += struct.pack('<I', len(record_data))
            output += struct.pack('<I', 0)  # flags
            output += struct.pack('<I', 0)  # formID (for non-header)
            output += record_data
        
        # Update header size
        header_size = len(output) - 4
        struct.pack_into('<I', output, 4, header_size)
        
        logger.info(f"ESP size: {len(output)} bytes")
        return bytes(output)

# ─── Navmesh Generator ─────────────────────────────────────────
class NavmeshGenerator:
    def __init__(self, heightmap: np.ndarray, water_height: float = -1000):
        self.heightmap = heightmap
        self.water_height = water_height
        self.h, self.w = heightmap.shape
    
    def generate(self) -> Dict:
        """Generate navmesh tiles from heightmap."""
        # Navmesh tiles are 256x256 units typically
        tile_size = 256
        tiles_x = self.w // tile_size
        tiles_y = self.h // tile_size
        
        navmesh_tiles = []
        
        for ty in range(tiles_y):
            for tx in range(tiles_x):
                # Extract tile region
                y1, y2 = ty * tile_size, (ty + 1) * tile_size
                x1, x2 = tx * tile_size, (tx + 1) * tile_size
                tile_hm = self.heightmap[y1:y2, x1:x2]
                
                # Check if walkable (not too steep, not underwater)
                slope = self._compute_slope(tile_hm)
                avg_height = np.mean(tile_hm)
                
                if avg_height > self.water_height / 65535 and np.max(slope) < 0.7:  # ~35 degrees
                    # Generate navigation polygons
                    polys = self._generate_polygons(tile_hm, tx, ty)
                    if polys:
                        navmesh_tiles.append({
                            "tile_x": tx,
                            "tile_y": ty,
                            "polygons": polys,
                            "bounds": [x1, y1, x2, y2]
                        })
        
        return {"tiles": navmesh_tiles}
    
    def _compute_slope(self, patch: np.ndarray) -> np.ndarray:
        dy, dx = np.gradient(patch)
        return np.sqrt(dx*dx + dy*dy)
    
    def _generate_polygons(self, patch: np.ndarray, tx: int, ty: int) -> List:
        """Generate walkable polygons using marching squares."""
        # Simplified: create grid of quads where slope is acceptable
        polys = []
        stride = 16  # vertex spacing
        
        for y in range(0, patch.shape[0] - stride, stride):
            for x in range(0, patch.shape[1] - stride, stride):
                # Check 4 corners
                corners = [
                    patch[y, x],
                    patch[y, x + stride],
                    patch[y + stride, x],
                    patch[y + stride, x + stride]
                ]
                
                if all(c > self.water_height / 65535 for c in corners):
                    # Create quad
                    world_x = tx * 256 + x
                    world_y = ty * 256 + y
                    polys.append({
                        "vertices": [
                            [world_x, world_y, corners[0]],
                            [world_x + stride, world_y, corners[1]],
                            [world_x, world_y + stride, corners[2]],
                            [world_x + stride, world_y + stride, corners[3]]
                        ],
                        "flags": 0x0001  # walkable
                    })
        return polys

# ─── Main Entry Point ──────────────────────────────────────────
def build_worldspace(province: str, heightmap_path: Path, config_path: Path, output_path: Path):
    """Build complete worldspace ESP from heightmap and config."""
    logger.info(f"Building worldspace for {province}...")
    
    heightmap = np.load(heightmap_path)
    with open(config_path) as f:
        config = json.load(f)
    
    builder = WorldspaceBuilder(province, heightmap, config)
    esp_data = builder.build()
    
    # Also generate navmesh
    navmesh_gen = NavmeshGenerator(heightmap, config.get("water_height", -1000))
    navmesh = navmesh_gen.generate()
    
    with open(output_path, 'wb') as f:
        f.write(esp_data)
    
    # Save navmesh separately
    navmesh_path = output_path.with_suffix('.navmesh.json')
    with open(navmesh_path, 'w') as f:
        json.dump(navmesh, f, indent=2)
    
    logger.info(f"Worldspace saved to {output_path}")
    logger.info(f"Navmesh saved to {navmesh_path}")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Build CK worldspace ESP from heightmap")
    parser.add_argument("province", choices=["elsweyr", "blackmarsh"])
    parser.add_argument("--heightmap", required=True, help="Path to .npy heightmap")
    parser.add_argument("--config", required=True, help="Path to worldspace JSON config")
    parser.add_argument("--output", required=True, help="Output .esp path")
    args = parser.parse_args()
    
    build_worldspace(args.province, Path(args.heightmap), Path(args.config), Path(args.output))

if __name__ == "__main__":
    main()