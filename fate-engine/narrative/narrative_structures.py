#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Mythological Narrative Structures
====================================
Monomyth, tragedy, comedy, and other narrative shapes as fate pattern generators.
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum

from core.fate_core import FateThread, ThreadTension, Archetype, WeavePattern, FateEngine


class NarrativeShape(Enum):
    """Classical narrative structures."""
    MONOMYTH = "monomyth"           # Hero's journey
    TRAGEDY = "tragedy"             # Hamartia -> peripeteia -> anagnorisis
    COMEDY = "comedy"               # Confusion -> resolution -> celebration
    REBIRTH = "rebirth"             # Death -> underworld -> renewal
    QUEST = "quest"                 # Call -> road -> trials -> return
    RAGS_TO_RICHES = "rags_to_riches"  # Poverty -> trial -> triumph


@dataclass
class NarrativeBeat:
    """A single beat in a narrative structure."""
    name: str
    archetype: Archetype
    tension_shift: float  # -1.0 to 1.0, how tension changes
    description: str = ""
    required: bool = True  # Must this beat occur?


# Narrative beat definitions
NARRATIVE_BEATS: Dict[NarrativeShape, List[NarrativeBeat]] = {
    NarrativeShape.MONOMYTH: [
        NarrativeBeat("ordinary_world", Archetype.HERO, 0.0, "The hero's normal life", True),
        NarrativeBeat("call_to_adventure", Archetype.HERALD, 0.3, "A challenge appears", True),
        NarrativeBeat("refusal_of_call", Archetype.HERO, -0.2, "The hero hesitates", False),
        NarrativeBeat("meeting_mentor", Archetype.MENTOR, 0.4, "A guide appears", True),
        NarrativeBeat("crossing_threshold", Archetype.THRESHOLD, 0.5, "Leaving the known world", True),
        NarrativeBeat("tests_allies_enemies", Archetype.HERO, 0.2, "Trials begin", True),
        NarrativeBeat("approach_inmost_cave", Archetype.SHADOW, 0.6, "Approaching the abyss", True),
        NarrativeBeat("ordeal", Archetype.SHADOW, 0.9, "The central crisis", True),
        NarrativeBeat("reward", Archetype.HERO, -0.3, "Seizing the sword", True),
        NarrativeBeat("road_back", Archetype.HERALD, -0.1, "Return journey begins", True),
        NarrativeBeat("resurrection", Archetype.TRANSFORMER, 0.7, "Final test", True),
        NarrativeBeat("return_elixir", Archetype.MENTOR, -0.5, "Bringing wisdom home", True),
    ],
    
    NarrativeShape.TRAGEDY: [
        NarrativeBeat("hamartia", Archetype.HERO, 0.1, "The fatal flaw emerges", True),
        NarrativeBeat("peripeteia", Archetype.SHADOW, 0.8, "Reversal of fortune", True),
        NarrativeBeat("anagnorisis", Archetype.MENTOR, 0.4, "The terrible recognition", True),
        NarrativeBeat("catharsis", Archetype.TRANSFORMER, -0.6, "Purification through suffering", True),
    ],
    
    NarrativeShape.COMEDY: [
        NarrativeBeat("complication", Archetype.HERALD, 0.3, "Misunderstandings begin", True),
        NarrativeBeat("confusion", Archetype.SHADOW, 0.5, "Things grow chaotic", True),
        NarrativeBeat("recognition", Archetype.MENTOR, -0.4, "Truth revealed", True),
        NarrativeBeat("resolution", Archetype.HERO, -0.7, "Harmony restored", True),
    ],
    
    NarrativeShape.REBIRTH: [
        NarrativeBeat("fall", Archetype.SHADOW, 0.6, "Downward spiral", True),
        NarrativeBeat("dark_night", Archetype.TRANSFORMER, 0.4, "At the bottom", True),
        NarrativeBeat("awakening", Archetype.MENTOR, -0.3, "Glimmer of hope", True),
        NarrativeBeat("renaissance", Archetype.HERO, -0.8, "Reborn stronger", True),
    ],
}


class NarrativeWeaver:
    """
    Weaves fate threads into recognizable narrative structures.
    This is the 'mythological narrative structures' layer.
    """
    
    def __init__(self, engine: FateEngine):
        self.engine = engine
    
    def create_hero_journey(self, hero_name: str) -> WeavePattern:
        """
        Spawn threads for each beat of the hero's journey and weave them.
        """
        beats = NARRATIVE_BEATS[NarrativeShape.MONOMYTH]
        thread_ids = []
        
        for i, beat in enumerate(beats):
            thread = self.engine.spawn_thread(
                name=f"{hero_name}_{beat.name}",
                tension=ThreadTension.CHAOS if beat.tension_shift > 0 else ThreadTension.ORDER,
                archetype=beat.archetype,
                seed=i * 0.618033988749895
            )
            thread_ids.append(thread.id)
        
        pattern = self.engine.weave_pattern("monomyth", thread_ids)
        pattern.prophecy = self._encode_prophecy(beats, thread_ids)
        return pattern
    
    def create_tragedy(self, protagonist: str, antagonist: str) -> WeavePattern:
        """Weave a tragedy pattern."""
        beats = NARRATIVE_BEATS[NarrativeShape.TRAGEDY]
        thread_ids = []
        
        for beat in beats:
            archetype = beat.archetype if beat.archetype != Archetype.HERO else Archetype.SHADOW
            thread = self.engine.spawn_thread(
                name=f"{protagonist}_{beat.name}",
                tension=ThreadTension.DESTRUCTION if beat.tension_shift > 0.5 else ThreadTension.ORDER,
                archetype=archetype,
                seed=hash(beat.name) % 10000 / 10000.0
            )
            thread_ids.append(thread.id)
        
        pattern = self.engine.weave_pattern("tragedy", thread_ids)
        pattern.prophecy = f"From {protagonist} rises {antagonist}; all ends in silence."
        return pattern
    
    def _encode_prophecy(self, beats: List[NarrativeBeat], 
                        thread_ids: List[str]) -> str:
        """
        Encode the narrative pattern into a prophetic cipher.
        Uses a simple substitution based on thread IDs and beat order.
        """
        cipher_text = []
        for i, (beat, tid) in enumerate(zip(beats, thread_ids)):
            # Cipher: archetype initial + tension value + position
            arch_char = beat.archetype.name[0]
            tens_char = str(abs(int(beat.tension_shift * 10)))
            pos_char = chr(65 + (i % 26))
            cipher_text.append(f"{arch_char}{tens_char}{pos_char}")
        
        return "".join(cipher_text)
    
    def read_fate(self, thread: FateThread) -> Dict[str, Any]:
        """
        Interpret a thread's fate using narrative grammar.
        """
        omen = self.engine.read_omen(thread)
        
        # Determine narrative arc
        if thread.tension == ThreadTension.CHAOS:
            arc = "tragedy" if thread.entropy > 0.7 else "comedy"
        elif thread.tension == ThreadTension.ORDER:
            arc = "monomyth" if thread.entropy < 0.3 else "rebirth"
        elif thread.tension == ThreadTension.CREATION:
            arc = "quest"
        else:
            arc = "tragedy"
        
        return {
            "thread": thread.name,
            "arc": arc,
            "archetype": thread.archetype.name,
            "omen": omen,
            "entropy": thread.entropy,
            "warped": len(thread.woven_with) > 0,
            "cut": len(thread.cut_points) > 0
        }
