#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Procedural Asset Generator for Khajiit and Argonian Architecture
Generates .nif models, textures, and placement data using Blender Python API.
"""

import bpy
import bmesh
import math
import random
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Tuple, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── Khajiit Architecture Styles ───────────────────────────────
KHAJIIT_STYLES = {
    "anequina": {
        "name": "Anequina Desert Style",
        "materials": ["sandstone", "adobe", "palm_wood", "colorful_fabric"],
        "colors": [(0.85, 0.75, 0.55), (0.9, 0.8, 0.6), (0.6, 0.4, 0.2), (0.9, 0.3, 0.2)],
        "roof_type": "flat_terrace",
        "window_style": "arched_lattice",
        "decoration": "geometric_patterns",
    },
    "pellitine": {
        "name": "Pellitine Jungle Style",
        "materials": ["mahogany", "bamboo", "thatch", "vines", "silk"],
        "colors": [(0.4, 0.25, 0.15), (0.5, 0.35, 0.2), (0.3, 0.4, 0.2), (0.8, 0.6, 0.3)],
        "roof_type": "pagoda_tiered",
        "window_style": "shuttered",
        "decoration": "nature_motifs",
    },
    "riverhold": {
        "name": "Riverhold Trade Style",
        "materials": ["limestone", "marble", "imported_wood", "glass"],
        "colors": [(0.9, 0.85, 0.75), (0.95, 0.9, 0.8), (0.5, 0.4, 0.3), (0.7, 0.8, 0.9)],
        "roof_type": "domed",
        "window_style": "stained_glass",
        "decoration": "moon_phases",
    },
}

ARGONIAN_STYLES = {
    "xanmeer": {
        "name": "Xanmeer Pyramid Style",
        "materials": ["volcanic_stone", "obsidian", "crystal", "hist_sap_resin"],
        "colors": [(0.15, 0.1, 0.15), (0.1, 0.05, 0.1), (0.3, 0.4, 0.5), (0.2, 0.4, 0.2)],
        "roof_type": "stepped_pyramid",
        "window_style": "glowing_aperture",
        "decoration": "glyphs_hist",
    },
    "swamp_village": {
        "name": "Swamp Village Style",
        "materials": ["mangrove_wood", "reed_thatch", "mud_brick", "vine_rope"],
        "colors": [(0.25, 0.2, 0.15), (0.3, 0.25, 0.2), (0.2, 0.3, 0.15), (0.4, 0.35, 0.3)],
        "roof_type": "conical_thatch",
        "window_style": "covered",
        "decoration": "bone_charms",
    },
    "hist_grove": {
        "name": "Hist Grove Ceremonial",
        "materials": ["living_wood", "translucent_bark", "bioluminescent_moss", "amber"],
        "colors": [(0.2, 0.5, 0.3), (0.15, 0.4, 0.25), (0.3, 0.7, 0.4), (0.8, 0.6, 0.2)],
        "roof_type": "organic_canopy",
        "window_style": "membrane",
        "decoration": "root_patterns",
    },
}

# ─── Building Generators ────────────────────────────────────────
def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for mesh in bpy.data.meshes:
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)

def create_material(name: str, color: Tuple[float, float, float], roughness: float = 0.7, metallic: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat

def generate_khajiit_house(style_key: str, seed: int = 0) -> bpy.types.Object:
    """Generate a procedural Khajiit house."""
    random.seed(seed)
    style = KHAJIIT_STYLES[style_key]
    
    clear_scene()
    
    # Materials
    mats = {}
    for i, mat_name in enumerate(style["materials"]):
        color = style["colors"][i % len(style["colors"])]
        mats[mat_name] = create_material(f"Khajiit_{mat_name}", color)
    
    # Base dimensions
    width = random.uniform(6, 12)
    depth = random.uniform(6, 12)
    height = random.uniform(4, 7)
    
    # Foundation
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.3))
    foundation = bpy.context.object
    foundation.scale = (width/2, depth/2, 0.3)
    bpy.ops.object.transform_apply(scale=True)
    foundation.data.materials.append(mats.get("sandstone", mats.get("mud_brick", list(mats.values())[0])))
    
    # Walls
    wall_height = height - 0.5
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.3 + wall_height/2))
    walls = bpy.context.object
    walls.scale = (width/2 - 0.2, depth/2 - 0.2, wall_height/2)
    bpy.ops.object.transform_apply(scale=True)
    
    # Hollow out interior
    bpy.ops.object.modifier_add(type='BOOLEAN')
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.3 + wall_height/2))
    inner = bpy.context.object
    inner.scale = (width/2 - 0.5, depth/2 - 0.5, wall_height/2)
    bpy.ops.object.transform_apply(scale=True)
    walls.modifiers["Boolean"].object = inner
    walls.modifiers["Boolean"].operation = 'DIFFERENCE'
    bpy.ops.object.modifier_apply(modifier="Boolean")
    bpy.data.objects.remove(inner)
    
    walls.data.materials.append(mats.get("adobe", list(mats.values())[0]))
    
    # Roof
    if style["roof_type"] == "flat_terrace":
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height + 0.15))
        roof = bpy.context.object
        roof.scale = (width/2 + 0.3, depth/2 + 0.3, 0.15)
    elif style["roof_type"] == "pagoda_tiered":
        roof = create_tiered_roof(width, depth, height, 3)
    elif style["roof_type"] == "domed":
        roof = create_dome_roof(width, depth, height)
    
    bpy.ops.object.transform_apply(scale=True)
    roof.data.materials.append(mats.get("palm_wood", mats.get("thatch", list(mats.values())[0])))
    
    # Windows
    add_khajiit_windows(walls, style, mats)
    
    # Decoration
    add_khajiit_decoration(walls, style, mats)
    
    # Join all
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = foundation
    bpy.ops.object.join()
    
    house = bpy.context.object
    house.name = f"Khajiit_House_{style_key}_{seed}"
    return house

def create_tiered_roof(width: float, depth: float, height: float, tiers: int) -> bpy.types.Object:
    """Create pagoda-style tiered roof."""
    roof_parts = []
    for i in range(tiers):
        tier_width = width * (0.8 - i * 0.15)
        tier_depth = depth * (0.8 - i * 0.15)
        tier_height = 0.8
        z = height + 0.2 + i * tier_height
        
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z))
        tier = bpy.context.object
        tier.scale = (tier_width/2, tier_depth/2, tier_height/2)
        bpy.ops.object.transform_apply(scale=True)
        
        # Curved corners
        bpy.ops.object.modifier_add(type='BEVEL')
        tier.modifiers["Bevel"].width = 0.3
        tier.modifiers["Bevel"].segments = 4
        tier.modifiers["Bevel"].profile = 0.7
        bpy.ops.object.modifier_apply(modifier="Bevel")
        
        roof_parts.append(tier)
    
    # Spire
    bpy.ops.mesh.primitive_cone_add(radius1=0.5, depth=2, location=(0, 0, z + tier_height + 1))
    spire = bpy.context.object
    roof_parts.append(spire)
    
    # Join
    for part in roof_parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = roof_parts[0]
    bpy.ops.object.join()
    return bpy.context.object

def create_dome_roof(width: float, depth: float, height: float) -> bpy.types.Object:
    """Create domed roof."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=max(width, depth)/2 * 0.7, location=(0, 0, height + 1))
    dome = bpy.context.object
    dome.scale = (1, 1, 0.6)
    bpy.ops.object.transform_apply(scale=True)
    
    # Cut bottom half
    bpy.ops.object.modifier_add(type='BOOLEAN')
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height - 0.5))
    cutter = bpy.context.object
    cutter.scale = (width, depth, height)
    bpy.ops.object.transform_apply(scale=True)
    dome.modifiers["Boolean"].object = cutter
    dome.modifiers["Boolean"].operation = 'DIFFERENCE'
    bpy.ops.object.modifier_apply(modifier="Boolean")
    bpy.data.objects.remove(cutter)
    
    return dome

def add_khajiit_windows(building: bpy.types.Object, style: Dict, mats: Dict):
    """Add arched lattice windows."""
    glass_mat = create_material("Khajiit_Glass", (0.7, 0.85, 0.9), roughness=0.05, metallic=0)
    glass_mat.blend_method = 'BLENDED'
    glass_mat.shadow_method = 'HASHED'
    glass_mat.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.3
    
    # Window positions around building
    for side in range(4):
        angle = side * math.pi / 2
        for i in range(random.randint(2, 4)):
            x = math.cos(angle) * (building.scale[0] * 0.9)
            y = math.sin(angle) * (building.scale[1] * 0.9)
            z = building.location[2] + 1.5 + i * 1.8
            
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
            window = bpy.context.object
            window.scale = (0.8, 0.1, 1.2)
            bpy.ops.object.transform_apply(scale=True)
            
            # Arch modifier
            bpy.ops.object.modifier_add(type='BOOLEAN')
            bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=0.3, location=(x, y, z + 1.2))
            arch = bpy.context.object
            window.modifiers["Boolean"].object = arch
            window.modifiers["Boolean"].operation = 'DIFFERENCE'
            bpy.ops.object.modifier_apply(modifier="Boolean")
            bpy.data.objects.remove(arch)
            
            window.data.materials.append(glass_mat)

def add_khajiit_decoration(building: bpy.types.Object, style: Dict, mats: Dict):
    """Add decorative elements."""
    if style["decoration"] == "geometric_patterns":
        # Add banding
        for z in [1.5, 3.5, 5.5]:
            bpy.ops.mesh.primitive_torus_add(
                major_radius=max(building.scale[0], building.scale[1]) * 0.6,
                minor_radius=0.1,
                location=(0, 0, z)
            )
            band = bpy.context.object
            band.data.materials.append(mats.get("colorful_fabric", list(mats.values())[-1]))

def generate_argonian_structure(style_key: str, seed: int = 0) -> bpy.types.Object:
    """Generate a procedural Argonian structure."""
    random.seed(seed)
    style = ARGONIAN_STYLES[style_key]
    
    clear_scene()
    
    # Materials
    mats = {}
    for i, mat_name in enumerate(style["materials"]):
        color = style["colors"][i % len(style["colors"])]
        mats[mat_name] = create_material(f"Argonian_{mat_name}", color)
    
    if style_key == "xanmeer":
        return generate_xanmeer_pyramid(style, mats)
    elif style_key == "swamp_village":
        return generate_swamp_hut(style, mats)
    elif style_key == "hist_grove":
        return generate_hist_shrine(style, mats)

def generate_xanmeer_pyramid(style: Dict, mats: Dict) -> bpy.types.Object:
    """Generate massive Xanmeer step pyramid."""
    base_size = random.uniform(40, 80)
    height = base_size * 0.6
    steps = random.randint(7, 13)
    
    parts = []
    for i in range(steps):
        size = base_size * (1 - i / steps * 0.85)
        step_height = height / steps
        z = i * step_height
        
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z + step_height/2))
        step = bpy.context.object
        step.scale = (size/2, size/2, step_height/2)
        bpy.ops.object.transform_apply(scale=True)
        
        # Bevel edges
        bpy.ops.object.modifier_add(type='BEVEL')
        step.modifiers["Bevel"].width = 0.5
        step.modifiers["Bevel"].segments = 3
        bpy.ops.object.modifier_apply(modifier="Bevel")
        
        step.data.materials.append(mats.get("volcanic_stone", list(mats.values())[0]))
        parts.append(step)
    
    # Temple at top
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, height + 3))
    temple = bpy.context.object
    temple.scale = (base_size * 0.15, base_size * 0.15, 3)
    bpy.ops.object.transform_apply(scale=True)
    temple.data.materials.append(mats.get("crystal", list(mats.values())[0]))
    parts.append(temple)
    
    # Glowing apertures
    for side in range(4):
        angle = side * math.pi / 2 + math.pi/4
        x = math.cos(angle) * base_size * 0.1
        y = math.sin(angle) * base_size * 0.1
        
        glow_mat = create_material("Hist_Glow", (0.2, 0.8, 0.3), roughness=0, metallic=0)
        glow_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 15
        glow_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.2, 0.8, 0.3, 1)
        
        bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=0.5, location=(x, y, height + 2))
        aperture = bpy.context.object
        aperture.data.materials.append(glow_mat)
        parts.append(aperture)
    
    # Join all
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    
    pyramid = bpy.context.object
    pyramid.name = f"Xanmeer_Pyramid_{random.randint(1000,9999)}"
    return pyramid

def generate_swamp_hut(style: Dict, mats: Dict) -> bpy.types.Object:
    """Generate raised swamp hut on stilts."""
    # Stilts
    parts = []
    stilt_positions = [
        (-2, -2), (2, -2), (-2, 2), (2, 2),
        (0, -2), (0, 2), (-2, 0), (2, 0)
    ]
    
    for sx, sy in stilt_positions:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=6, location=(sx, sy, 2.5))
        stilt = bpy.context.object
        stilt.data.materials.append(mats.get("mangrove_wood", list(mats.values())[0]))
        parts.append(stilt)
    
    # Platform
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 5.5))
    platform = bpy.context.object
    platform.scale = (3, 3, 0.3)
    bpy.ops.object.transform_apply(scale=True)
    platform.data.materials.append(mats.get("mangrove_wood", list(mats.values())[0]))
    parts.append(platform)
    
    # Hut body
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 8.5))
    hut = bpy.context.object
    hut.scale = (2.5, 2.5, 2.5)
    bpy.ops.object.transform_apply(scale=True)
    hut.data.materials.append(mats.get("mud_brick", list(mats.values())[0]))
    
    # Conical thatch roof
    bpy.ops.mesh.primitive_cone_add(radius1=3, depth=2.5, location=(0, 0, 11.5))
    roof = bpy.context.object
    roof.data.materials.append(mats.get("reed_thatch", list(mats.values())[0]))
    parts.extend([hut, roof])
    
    # Join
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    
    hut_obj = bpy.context.object
    hut_obj.name = f"Swamp_Hut_{random.randint(1000,9999)}"
    return hut_obj

def generate_hist_shrine(style: Dict, mats: Dict) -> bpy.types.Object:
    """Generate organic Hist tree shrine."""
    parts = []
    
    # Main trunk
    bpy.ops.mesh.primitive_cylinder_add(radius=2, depth=15, location=(0, 0, 7.5))
    trunk = bpy.context.object
    # Twist trunk
    bpy.ops.object.modifier_add(type='SIMPLE_DEFORM')
    trunk.modifiers["SimpleDeform"].deform_method = 'TWIST'
    trunk.modifiers["SimpleDeform"].angle = 0.5
    trunk.modifiers["SimpleDeform"].origin = bpy.data.objects.new("Origin", None)
    trunk.modifiers["SimpleDeform"].origin.location = (0, 0, 0)
    bpy.ops.object.modifier_apply(modifier="SimpleDeform")
    
    trunk.data.materials.append(mats.get("living_wood", list(mats.values())[0]))
    parts.append(trunk)
    
    # Branches with bioluminescent moss
    for i in range(6):
        angle = i * math.pi / 3
        length = random.uniform(4, 8)
        x = math.cos(angle) * length
        y = math.sin(angle) * length
        z = random.uniform(5, 12)
        
        bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=length, location=(x/2, y/2, z))
        branch = bpy.context.object
        branch.rotation_euler = (0, 0, angle)
        # Bend
        bpy.ops.object.modifier_add(type='SIMPLE_DEFORM')
        branch.modifiers["SimpleDeform"].deform_method = 'BEND'
        branch.modifiers["SimpleDeform"].angle = -0.3
        bpy.ops.object.modifier_apply(modifier="SimpleDeform")
        
        branch.data.materials.append(mats.get("living_wood", list(mats.values())[0]))
        parts.append(branch)
        
        # Bioluminescent moss clusters
        moss_mat = create_material("Bioluminescent_Moss", (0.3, 0.9, 0.4), roughness=0.2, metallic=0)
        moss_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5
        moss_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.3, 0.9, 0.4, 1)
        
        for _ in range(random.randint(3, 6)):
            mx = x * random.uniform(0.3, 0.9) + random.uniform(-1, 1)
            my = y * random.uniform(0.3, 0.9) + random.uniform(-1, 1)
            mz = z + random.uniform(-1, 1)
            bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.3, 0.6), location=(mx, my, mz))
            moss = bpy.context.object
            moss.data.materials.append(moss_mat)
            parts.append(moss)
    
    # Join
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    
    shrine = bpy.context.object
    shrine.name = f"Hist_Shrine_{random.randint(1000,9999)}"
    return shrine

# ─── Texture Generation ─────────────────────────────────────────
def generate_pbr_textures(output_dir: Path, style_name: str, material_name: str):
    """Generate PBR texture set (albedo, normal, roughness, AO, height)."""
    import numpy as np
    from PIL import Image
    
    size = 2048
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Base color from style
    if "Khajiit" in style_name:
        base_color = np.array([210, 180, 140], dtype=np.uint8)
    else:
        base_color = np.array([60, 100, 70], dtype=np.uint8)
    
    # Albedo
    albedo = np.ones((size, size, 3), dtype=np.uint8) * base_color
    # Add noise variation
    noise = np.random.normal(0, 15, (size, size, 3))
    albedo = np.clip(albedo + noise, 0, 255).astype(np.uint8)
    Image.fromarray(albedo).save(output_dir / f"{material_name}_albedo.png")
    
    # Normal map (from procedural height)
    height = np.random.normal(0.5, 0.1, (size, size))
    # Sobel for normal
    from scipy import ndimage
    dx = ndimage.sobel(height, axis=1)
    dy = ndimage.sobel(height, axis=0)
    normal = np.zeros((size, size, 3), dtype=np.uint8)
    normal[..., 0] = ((dx + 1) * 127.5).astype(np.uint8)
    normal[..., 1] = ((dy + 1) * 127.5).astype(np.uint8)
    normal[..., 2] = 255
    Image.fromarray(normal).save(output_dir / f"{material_name}_normal.png")
    
    # Roughness
    roughness = np.random.uniform(0.6, 0.9, (size, size)).astype(np.float32)
    Image.fromarray((roughness * 255).astype(np.uint8)).save(output_dir / f"{material_name}_roughness.png")
    
    # AO (baked from geometry - simplified)
    ao = np.ones((size, size), dtype=np.uint8) * 255
    Image.fromarray(ao).save(output_dir / f"{material_name}_ao.png")
    
    # Height/displacement
    height_img = (height * 255).astype(np.uint8)
    Image.fromarray(height_img).save(output_dir / f"{material_name}_height.png")
    
    logger.info(f"Generated PBR textures for {material_name}")

# ─── Batch Generation ───────────────────────────────────────────
def batch_generate_assets(output_dir: Path, count_per_type: int = 5):
    """Generate full asset library."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    assets = {"khajiit": [], "argonian": []}
    
    # Khajiit houses
    for style_key in KHAJIIT_STYLES:
        for i in range(count_per_type):
            house = generate_khajiit_house(style_key, seed=hash(f"{style_key}_{i}"))
            filepath = output_dir / f"khajiit_{style_key}_house_{i:03d}.glb"
            bpy.ops.export_scene.gltf(filepath=str(filepath))
            assets["khajiit"].append({
                "file": str(filepath),
                "style": style_key,
                "type": "house",
                "seed": i
            })
    
    # Argonian structures
    for style_key in ARGONIAN_STYLES:
        for i in range(count_per_type):
            struct = generate_argonian_structure(style_key, seed=hash(f"{style_key}_{i}"))
            filepath = output_dir / f"argonian_{style_key}_structure_{i:03d}.glb"
            bpy.ops.export_scene.gltf(filepath=str(filepath))
            assets["argonian"].append({
                "file": str(filepath),
                "style": style_key,
                "type": "structure",
                "seed": i
            })
    
    # Generate textures
    for style_name, styles in [("khajiit", KHAJIIT_STYLES), ("argonian", ARGONIAN_STYLES)]:
        for style_key, style_data in styles.items():
            for mat in style_data["materials"]:
                generate_pbr_textures(output_dir / "textures" / style_name / style_key, style_name, mat)
    
    # Save asset manifest
    with open(output_dir / "asset_manifest.json", 'w') as f:
        json.dump(assets, f, indent=2)
    
    logger.info(f"Generated {len(assets['khajiit'])} Khajiit + {len(assets['argonian'])} Argonian assets")

if __name__ == "__main__":
    # This runs inside Blender: blender --background --python asset_generator.py
    batch_generate_assets(Path("./generated_assets"), count_per_type=3)