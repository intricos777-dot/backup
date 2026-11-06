#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot)
"""
Twilight Elysium Dream Engine
==============================
Reads MP3 audio + game scripts (Dark Souls JSON data) and procedurally
generates 3D renderings that "dream" the game world into existence.

Based on DS1/DS2/DS3 data: weapons, enemies, maps, combat.
"""

from __future__ import annotations
import json
import math
import random
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from renderer import Vec3, Scene, SceneObject, Triangle, Shader, WireframeShader

REPO_ROOT = Path.home() / "Projects" / "twilight-elysium"
CONTENT_DIR = REPO_ROOT / "Content"
ASSETS_DIR = REPO_ROOT / "assets"


class AudioDreamState:
    """State extracted from audio for dream generation."""
    def __init__(self):
        self.beat: bool = False
        self.energy: float = 0.0
        self.bass: float = 0.0
        self.mid: float = 0.0
        self.treble: float = 0.0
        self.spectrum: np.ndarray = np.zeros(64)
        self.time: float = 0.0
        self.phase: float = 0.0


class ScriptDreamState:
    """State extracted from game scripts for dream generation."""
    def __init__(self):
        self.weapons: List[Dict] = []
        self.enemies: List[Dict] = []
        self.locations: List[Dict] = []
        self.combat_events: List[Dict] = []
        self.current_location: Optional[Dict] = None
        self.current_enemy: Optional[Dict] = None
        self.current_weapon: Optional[Dict] = None


class DreamGenerator:
    """
    Procedurally generates 3D scenes from audio + game script data.
    This is the 'dreaming' layer — music and scripts become geometry.
    """
    
    def __init__(self):
        self.audio_state = AudioDreamState()
        self.script_state = ScriptDreamState()
        self.dream_objects: List[SceneObject] = []
        self.dream_particles: List[Tuple[float, float, float, float]] = []
        self.seed: float = 0.0
        
    def load_scripts(self):
        """Load Dark Souls script data."""
        weapons_candidates = [
            CONTENT_DIR / "Data" / "DS1_Weapons.json",
            REPO_ROOT.parent / "DarkSoulsRemakeTrilogy" / "Content" / "Data" / "DS1_Weapons.json",
            REPO_ROOT.parent / "DarkSoulsRemakeTrilogy" / "Content" / "Data" / "DS2_Weapons.json",
            REPO_ROOT.parent / "DarkSoulsRemakeTrilogy" / "Content" / "Data" / "DS3_Weapons.json",
        ]
        for weapons_file in weapons_candidates:
            if weapons_file.exists():
                try:
                    data = json.loads(weapons_file.read_text())
                    items = data if isinstance(data, list) else data.get("weapons", [])
                    self.script_state.weapons.extend(items)
                except Exception:
                    pass
        
        enemies_candidates = [
            CONTENT_DIR / "Data" / "DS1_Enemies.json",
            REPO_ROOT.parent / "DarkSoulsRemakeTrilogy" / "Content" / "Data" / "DS1_Enemies.json",
            REPO_ROOT.parent / "DarkSoulsRemakeTrilogy" / "Content" / "Data" / "DS2_Enemies.json",
            REPO_ROOT.parent / "DarkSoulsRemakeTrilogy" / "Content" / "Data" / "DS3_Enemies.json",
        ]
        for enemies_file in enemies_candidates:
            if enemies_file.exists():
                try:
                    data = json.loads(enemies_file.read_text())
                    items = data if isinstance(data, list) else data.get("enemies", [])
                    self.script_state.enemies.extend(items)
                except Exception:
                    pass
        
        maps_candidates = [
            CONTENT_DIR / "Maps",
            REPO_ROOT.parent / "DarkSoulsRemakeTrilogy" / "Content" / "Maps",
        ]
        for maps_dir in maps_candidates:
            if maps_dir.exists():
                for map_file in maps_dir.glob("*.json"):
                    try:
                        data = json.loads(map_file.read_text())
                        self.script_state.locations.append({
                            "name": map_file.stem,
                            "data": data
                        })
                    except Exception:
                        pass
        
        if self.script_state.locations:
            self.script_state.current_location = self.script_state.locations[0]
    
    def update_audio(self, audio_analyzer, time: float):
        """Update dream state from audio analysis."""
        self.audio_state.time = time
        self.audio_state.phase = time * 2.0 * math.pi
        
        if audio_analyzer:
            self.audio_state.beat = audio_analyzer.is_beat(time)
            self.audio_state.energy = audio_analyzer.get_energy(time)
            spec = audio_analyzer.get_spectrum_at_time(time)
            if len(spec) >= 64:
                self.audio_state.spectrum = spec[:64]
            elif len(spec) > 0:
                self.audio_state.spectrum = np.pad(spec, (0, 64 - len(spec)))
            
            if len(spec) >= 32:
                self.audio_state.bass = np.mean(spec[:8])
                self.audio_state.mid = np.mean(spec[8:32])
                self.audio_state.treble = np.mean(spec[32:])
            else:
                self.audio_state.bass = self.audio_state.mid = self.audio_state.treble = 0.0
