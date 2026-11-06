#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot)
"""
Content Dream Engine
=====================
Scrape, generate, and compose 3D scenes from:
- Web assets (shaders, models, textures)
- Audio analysis (MP3s, songs)
- Game scripts (Dark Souls JSON data)
- Narrative directives and character events

Usage:
    dream.py scrape shaders
    dream.py scrape models
    dream.py dream <song.mp3> [--storyline dark_souls_hero_journey]
    dream.py generate character "knight" --weapon longsword
    dream.py compose <song.mp3> --output video.mp4
"""

from __future__ import annotations
import argparse
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add tools to path
sys.path.insert(0, str(Path(__file__).parent))

from dream_engine import DreamGenerator, create_dream_scene
from renderer import SoftwareRenderer, WIDTH, HEIGHT, FPS, Vec3
from asset_scraper import scrape_shadertoy, scrape_gltf_models, scrape_poly_haven

REPO_ROOT = Path.home() / "Projects" / "twilight-elysium"
CONTENT_DIR = REPO_ROOT / "Content"
ASSETS_DIR = REPO_ROOT / "assets"
OUTPUT_DIR = REPO_ROOT / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class ContentDreamEngine:
    """
    Unified engine that combines scraping, generation, and composition.
    """
    
    def __init__(self):
        self.dream_generator = DreamGenerator()
        self.renderer = SoftwareRenderer()
        self.last_scene = None
        self.audio_file = None
        
    def scrape(self, asset_type: str, dry_run: bool = False):
        """Scrape assets from the web."""
        print(f"[DreamEngine] Scraping {asset_type}...")
        
        if asset_type in ["shaders", "all"]:
            print("[DreamEngine] Fetching shaders from Shadertoy...")
            shaders = scrape_shadertoy(dry_run=dry_run)
            print(f"[DreamEngine] Downloaded {len(shaders)} shaders")
        
        if asset_type in ["models", "all"]:
            print("[DreamEngine] Fetching models from Khronos glTF samples...")
            models = scrape_gltf_models(dry_run=dry_run)
            print(f"[DreamEngine] Downloaded {len(models)} models")
        
        if asset_type in ["textures", "all"]:
            print("[DreamEngine] Fetching textures from Poly Haven...")
            textures = scrape_poly_haven(dry_run=dry_run)
            print(f"[DreamEngine] Downloaded {len(textures)} textures")
    
    def load_scripts(self):
        """Load game scripts and narrative data."""
        self.dream_generator.load_scripts()
        print("[DreamEngine] Loaded game scripts and narrative data")
    
    def set_audio(self, mp3_path: str):
        """Set the audio file for dreaming."""
        from tools.renderer import AudioAnalyzer
        self.audio_file = Path(mp3_path)
        if not self.audio_file.exists():
            print(f"[DreamEngine] ERROR: Audio file not found: {mp3_path}")
            return False
        
        print(f"[DreamEngine] Loading audio: {self.audio_file.name}")
        self.audio_analyzer = AudioAnalyzer(self.audio_file)
        if not self.audio_analyzer.extract():
            print("[DreamEngine] ERROR: Failed to extract audio data")
            return False
        print("[DreamEngine] Audio analysis complete")
        return True
    
    def dream(self, storyline: Optional[str] = None):
        """
        Generate a dream scene from current state.
        If storyline is specified, override the default generation.
        """
        if storyline:
            self._apply_storyline(storyline)
