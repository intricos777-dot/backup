#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Chaos Attractors
================
Strange attractors for fate trajectory prediction.
Each attractor is a mathematical soul that shapes how threads move.
"""

from __future__ import annotations
import math
from typing import Tuple, List
from dataclasses import dataclass

from core.fate_core import FateThread, ThreadTension


@dataclass
class AttractorParams:
    """Parameters that define an attractor's character."""
    sigma: float = 10.0
    rho: float = 28.0
    beta: float = 8.0 / 3.0
    scale: float = 1.0
    damping: float = 0.98


class ChaosAttractor:
    """
    Base attractor class. Subclasses implement specific chaotic systems.
    """
    def __init__(self, params: AttractorParams):
        self.params = params
    
    def step(self, state: Tuple[float, float, float], dt: float = 0.01) -> Tuple[float, float, float]:
        """Evolve state by one timestep."""
        raise NotImplementedError
    
    def trajectory(self, initial: Tuple[float, float, float], 
                   steps: int = 1000, dt: float = 0.01) -> List[Tuple[float, float, float]]:
        """Generate a trajectory through phase space."""
        state = initial
        traj = [state]
        for _ in range(steps):
            state = self.step(state, dt)
            traj.append(state)
        return traj


class LorenzAttractor(ChaosAttractor):
    """
    The Lorenz attractor - the butterfly effect made visible.
    Models sensitive dependence on initial conditions.
    """
    def step(self, state: Tuple[float, float, float], dt: float = 0.01) -> Tuple[float, float, float]:
        x, y, z = state
        p = self.params
        
        dx = p.sigma * (y - x) * dt
        dy = (x * (p.rho - z) - y) * dt
        dz = (x * y - p.beta * z) * dt
        
        return (
            x + dx * p.scale,
            y + dy * p.scale,
            z + dz * p.scale
        )


class RosslerAttractor(ChaosAttractor):
    """
    The Rössler attractor - simpler, more circular chaos.
    """
    def __init__(self):
        super().__init__(AttractorParams(sigma=0.2, rho=0.2, beta=5.7, scale=1.0))
    
    def step(self, state: Tuple[float, float, float], dt: float = 0.01) -> Tuple[float, float, float]:
        x, y, z = state
        p = self.params
        
        dx = (-y - z) * dt
        dy = (x + p.sigma * y) * dt
        dz = (p.beta + z * (x - p.rho)) * dt
        
        return (x + dx, y + dy, z + dz)


class AizawaAttractor(ChaosAttractor):
    """
    The Aizawa attractor - beautiful, torus-like chaotic orbit.
    """
    def __init__(self):
        super().__init__(AttractorParams(scale=1.0))
    
    def step(self, state: Tuple[float, float, float], dt: float = 0.01) -> Tuple[float, float, float]:
        x, y, z = state
        a, b, c, d, e, f = 0.95, 0.7, 0.6, 3.5, 0.25, 0.1
        
        dx = ((z - b) * x - d * y) * dt
        dy = (d * x + (z - b) * y) * dt
        dz = (c + a * z - z**3 / 3 - (x**2 + y**2) * (1 + e * z) + f * z * x**3) * dt
        
        return (x + dx, y + dy, z + dz)


# Mapping: thread tension -> attractor type
TENSION_ATTRACTOR_MAP = {
    ThreadTension.ORDER: LorenzAttractor,
    ThreadTension.CHAOS: RosslerAttractor,
    ThreadTension.CREATION: AizawaAttractor,
    ThreadTension.DESTRUCTION: LorenzAttractor,  # Destructive order
}


def get_attractor_for_thread(thread: FateThread) -> ChaosAttractor:
    """Return the attractor that governs a thread's motion."""
    attractor_class = TENSION_ATTRACTOR_MAP.get(thread.tension, LorenzAttractor)
    return attractor_class()


def thread_to_phase_space(thread: FateThread, steps: int = 100) -> List[Tuple[float, float, float]]:
    """
    Convert a thread's fate into a phase space trajectory.
    The thread's tension, entropy, and seed determine initial conditions.
    """
    attractor = get_attractor_for_thread(thread)
    
    # Initial state derived from thread properties
    seed = thread.seed or 0.0
    initial = (
        seed % 10.0,
        (seed * 0.618) % 10.0,
        (seed * 0.382) % 10.0
    )
    
    return attractor.trajectory(initial, steps=steps)


def calculate_lyapunov(thread: FateThread, steps: int = 500) -> float:
    """
    Estimate the Lyapunov exponent - the thread's sensitivity to initial conditions.
    Positive = chaotic fate, negative = ordered destiny.
    """
    attractor = get_attractor_for_thread(thread)
    seed = thread.seed or 0.0
    initial = (seed % 10.0, (seed * 0.618) % 10.0, (seed * 0.382) % 10.0)
    
    # Two nearby initial conditions
    delta = 0.0001
    state1: Tuple[float, float, float] = initial  # type: ignore[assignment]
    state2 = (initial[0] + delta, initial[1], initial[2])
    
    distances = []
    for _ in range(steps):
        state1 = attractor.step(state1)
        state2 = attractor.step(state2)
        
        d = math.sqrt(sum((a - b)**2 for a, b in zip(state1, state2)))
        distances.append(d)
        
        # Renormalize to prevent overflow
        if d > 0:
            state2 = tuple(state1[i] + (state2[i] - state1[i]) * delta / d 
                          for i in range(3))
    
    # Lyapunov ≈ average log divergence rate
    if len(distances) < 2:
        return 0.0
    
    log_ratios = [math.log(distances[i+1] / max(distances[i], 1e-10)) 
                  for i in range(len(distances) - 1)]
    return sum(log_ratios) / len(log_ratios)
