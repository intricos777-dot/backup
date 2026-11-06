#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
FateEngine Core
===============
Thread, engine, and weave data structures.
"""

from __future__ import annotations
import time
import uuid
import math
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum

class ThreadTension(Enum):
    """The four classical tensions that govern fate threads."""
    ORDER = 0        # Structure, law, destiny
    CHAOS = 1        # Entropy, disruption, chance
    CREATION = 2     # Genesis, birth, becoming
    DESTRUCTION = 3  # Ending, death, transformation


class Archetype(Enum):
    """Mythological archetypes as narrative primitives."""
    HERO = 0         # The protagonist on a quest
    SHADOW = 1       # The antagonist, dark self
    MENTOR = 2       # The guide, wise elder
    HERALD = 3       # The messenger, change bringer
    THRESHOLD = 4    # The guardian, liminal figure
    TRANSFORMER = 5  # The shape-shifter, catalyst


@dataclass
class FateThread:
    """
    A single thread of fate - a trajectory through state space.
    Threads have tension, weave into patterns, and can be cut or mended.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = "unnamed"
    tension: ThreadTension = ThreadTension.CHAOS
    archetype: Archetype = Archetype.HERO
    entropy: float = 0.0
    age: float = 0.0
    seed: Optional[float] = None
    
    # State through time
    positions: List[tuple] = field(default_factory=list)
    velocities: List[tuple] = field(default_factory=list)
    events: List[Dict[str, Any]] = field(default_factory=list)
    
    # Weave connections
    woven_with: List[str] = field(default_factory=list)  # Other thread IDs
    cut_points: List[float] = field(default_factory=list)  # Times where thread was severed
    
    def weave_with(self, other: FateThread) -> None:
        """Weave two threads together - they now influence each other."""
        if other.id not in self.woven_with:
            self.woven_with.append(other.id)
        if self.id not in other.woven_with:
            other.woven_with.append(self.id)
    
    def cut(self, when: float) -> None:
        """Sever the thread at a point in time."""
        self.cut_points.append(when)
    
    def record_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Record a fate event on this thread."""
        self.events.append({
            "type": event_type,
            "time": self.age,
            "data": data
        })


@dataclass
class WeavePattern:
    """
    A pattern in the weave - how multiple threads interact.
    Pattern types echo mythological structures.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    pattern_type: str = "unknown"  # hero_journey, tragedy, comedy, etc.
    threads: List[str] = field(default_factory=list)
    symmetry: float = 0.0  # 0=asymmetric, 1=perfect symmetry
    resonance: float = 0.0  # How strongly pattern manifests
    prophecy: str = ""  # The encoded prediction


class FateEngine:
    """
    The Fate Engine - weaves threads into patterns, reads omens.
    """
    
    def __init__(self, seed: Optional[float] = None):
        if seed is None:
            seed = time.time() % 2**32
        self.seed = seed
        self.threads: Dict[str, FateThread] = {}
        self.patterns: List[WeavePattern] = []
        self.entropy_pool: float = 0.0
        self.causal_chain: List[Dict] = []
    
    def spawn_thread(self, name: str, tension: ThreadTension = ThreadTension.CHAOS,
                     archetype: Archetype = Archetype.HERO,
                     seed: Optional[float] = None) -> FateThread:
        """Create a new thread of fate."""
        thread = FateThread(
            name=name,
            tension=tension,
            archetype=archetype,
            seed=seed or (self.seed + len(self.threads) * 0.618)
        )
        self.threads[thread.id] = thread
        return thread
    
    def weave_pattern(self, pattern_type: str, thread_ids: List[str]) -> WeavePattern:
        """Weave threads into a named pattern."""
        pattern = WeavePattern(
            pattern_type=pattern_type,
            threads=thread_ids,
            resonance=0.5 + 0.5 * math.sin(self.seed)
        )
        self.patterns.append(pattern)
        return pattern
    
    def read_omen(self, thread: FateThread, lookahead: float = 1.0) -> Dict[str, Any]:
        """
        Read what fate holds for a thread.
        Returns an omen dictionary with prediction, tension, and portents.
        """
        # Calculate attractor state
        phase = thread.age * 0.1
        tension_val = float(thread.tension.value) / 3.0
        
        # The omen emerges from chaos + order tension
        omen_strength = (math.sin(phase * 6.28) * tension_val + 
                        math.cos(phase * 3.14) * (1 - tension_val))
        
        # Determine outcome archetype
        if omen_strength > 0.3:
            outcome = "ascension"
            portents = ["flame", "crown", "sword"]
        elif omen_strength < -0.3:
            outcome = "descent"
            portents = ["shadow", "water", "bone"]
        else:
            outcome = "transformation"
            portents = ["wheel", "serpent", "mirror"]
        
        return {
            "thread": thread.name,
            "omen_strength": omen_strength,
            "outcome": outcome,
            "portents": portents,
            "tension": thread.tension.name,
            "archetype": thread.archetype.name,
            "prophecy": f"The {thread.name} shall know {outcome} through {portents[0]}"
        }
    
    def entropy(self) -> float:
        """Calculate the engine's total entropy."""
        if not self.threads:
            return 0.0
        entropies = [t.entropy for t in self.threads.values()]
        return sum(entropies) / len(entropies)
