# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Orbital Mechanics Module
Implements orbital calculations including vis-viva equation, Hohmann transfers, etc.
"""

import math
from dataclasses import dataclass
from typing import List, Tuple, Optional
from enum import Enum

# Import from our core modules
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D, G
from core.config import CelestialBody, STANDARD_GRAVITY

@dataclass
class Orbit:
    """Keplerian orbital elements"""
    semi_major_axis: float  # meters
    eccentricity: float     # dimensionless (0 = circular, <1 = elliptical)
    inclination: float      # radians
    longitude_ascending: float  # radians
    argument_periapsis: float   # radians
    true_anomaly: float         # radians
    central_body_mass: float    # kg
    central_body_radius: float  # meters
    
    @property
    def periapsis(self) -> float:
        """Periapsis distance from center"""
        return self.semi_major_axis * (1 - self.eccentricity)
    
    @property
    def apoapsis(self) -> float:
        """Apoapsis distance from center"""
        return self.semi_major_axis * (1 + self.eccentricity)
    
    @property
    def periapsis_altitude(self) -> float:
        """Periapsis altitude above surface"""
        return self.periapsis - self.central_body_radius
    
    @property
    def apoapsis_altitude(self) -> float:
        """Apoapsis altitude above surface"""
        return self.apoapsis - self.central_body_radius
    
    @property
    def orbital_period(self) -> float:
        """Orbital period in seconds (Kepler's third law)"""
        if self.semi_major_axis <= 0:
            return 0
        return 2 * math.pi * math.sqrt(
            self.semi_major_axis**3 / (G * self.central_body_mass)
        )
    
    @property
    def period(self) -> float:
        """Alias for orbital_period"""
        return self.orbital_period
    
    @property
    def specific_energy(self) -> float:
        """Specific orbital energy (J/kg)"""
        return -G * self.central_body_mass / (2 * self.semi_major_axis)
    
    def velocity_at_anomaly(self, true_anomaly: float) -> float:
        """Vis-viva equation: v^2 = GM(2/r - 1/a)"""
        r = self.semi_major_axis * (1 - self.eccentricity**2) / (
            1 + self.eccentricity * math.cos(true_anomaly)
        )
        return math.sqrt(G * self.central_body_mass * (2/r - 1/self.semi_major_axis))
    
    def velocity_at_periapsis(self) -> float:
        """Velocity at periapsis (fastest point)"""
        return math.sqrt(G * self.central_body_mass / (self.semi_major_axis * (1 - self.eccentricity)))
    
    def velocity_at_apoapsis(self) -> float:
        """Velocity at apoapsis (slowest point)"""
        return math.sqrt(G * self.central_body_mass / (self.semi_major_axis * (1 + self.eccentricity)))
    
    def angular_momentum(self) -> float:
        """Specific angular momentum (m^2/s)"""
        return math.sqrt(G * self.central_body_mass * self.semi_major_axis * (1 - self.eccentricity**2))


class TransferType(str, Enum):
    HOHMANN = "hohmann"
    BI_ELLIPTIC = "bi-elliptic"
    PARABOLIC = "parabolic"
    HYPERBOLIC = "hyperbolic"

@dataclass
class Maneuver:
    """Orbital maneuver specification"""
    delta_v: float  # m/s required
    duration: float  # seconds burn time
    direction: Tuple[float, float, float]  # unit vector direction
    type: str  # "burn", "coast", "flip", etc.

def calculate_hohmann_transfer(
    initial_orbit: Orbit,
    target_altitude: float
) -> Tuple[Maneuver, Maneuver, Orbit]:
    """
    Calculate Hohmann transfer between two circular orbits
    Returns: (first_burn, second_burn, transfer_orbit)
    """
    r1 = initial_orbit.semi_major_axis
    r2 = target_altitude + initial_orbit.central_body_radius
    
    # Transfer orbit semi-major axis
    a_transfer = (r1 + r2) / 2
    
    # Velocities
    v1_circular = math.sqrt(G * initial_orbit.central_body_mass / r1)
    v2_circular = math.sqrt(G * initial_orbit.central_body_mass / r2)
    v_periapsis = math.sqrt(G * initial_orbit.central_body_mass * (2/r1 - 1/a_transfer))
    v_apoapsis = math.sqrt(G * initial_orbit.central_body_mass * (2/r2 - 1/a_transfer))
    
    # Delta-Vs
    delta_v1 = abs(v_periapsis - v1_circular)  # First burn (raise apoapsis)
    delta_v2 = abs(v2_circular - v_apoapsis)    # Second burn (circularize)
    
    # Total delta-V
    total_delta_v = delta_v1 + delta_v2
    
    # Create transfer orbit
    transfer_orbit = Orbit(
        semi_major_axis=a_transfer,
        eccentricity=(r2 - r1) / (r2 + r1),
        inclination=initial_orbit.inclination,
        longitude_ascending=initial_orbit.longitude_ascending,
        argument_periapsis=initial_orbit.argument_periapsis,
        true_anomaly=0 if r1 < r2 else math.pi,
        central_body_mass=initial_orbit.central_body_mass,
        central_body_radius=initial_orbit.central_body_radius
    )
    
    # Create maneuvers (simplified - assuming prograde burns)
    burn1 = Maneuver(
        delta_v=delta_v1,
        duration=delta_v1 / 10,  # Approximate
        direction=(0, 1, 0),  # Prograde
        type="burn"
    )
    
    burn2 = Maneuver(
        delta_v=delta_v2,
        duration=delta_v2 / 10,
        direction=(0, 1, 0),  # Prograde
        type="burn"
    )
    
    return burn1, burn2, transfer_orbit

def calculate_lambert_target(
    initial_pos: Vector3D,
    final_pos: Vector3D,
    time_of_flight: float,
    central_mass: float
) -> Tuple[Vector3D, Vector3D]:
    """
    Lambert's problem: find orbit connecting two points in given time
    Returns: (initial_velocity, final_velocity)
    """
    r1 = initial_pos.magnitude()
    r2 = final_pos.magnitude()
    delta_r = (final_pos - initial_pos).magnitude()
    
    # Approximate solution (simplified)
    # For short transfers, use average
    c = math.acos(
        (r1**2 + r2**2 - delta_r**2) / (2 * r1 * r2)
    )
    
    # Semi-perimeter
    s = (r1 + r2 + delta_r) / 2
    
    # Area of triangle
    area = math.sqrt(s * (s - r1) * (s - r2) * (s - delta_r))
    
    # Chord length
    chord = delta_r
    
    # Mean motion
    n = math.sqrt(G * central_mass / (r1 * r2 * r1 + r2 * r1 * r2)**2)
    
    # Simple velocity approximation
    v1_mag = math.sqrt(G * central_mass / r1) * 1.1  # Rough approximation
    v2_mag = math.sqrt(G * central_mass / r2) * 0.9
    
    # Direction vectors
    v1_dir = Vector3D(-initial_pos.y, initial_pos.x, 0).normalized()
    v2_dir = Vector3D(-final_pos.y, final_pos.x, 0).normalized()
    
    return v1_dir * v1_mag, v2_dir * v2_mag

def calculate_gravity_turn_trajectory(
    initial_altitude: float,
    final_inclination: float,
    escape_velocity: float,
    gravity: float
) -> List[Vector3D]:
    """
    Calculate gravity turn trajectory points
    """
    points = []
    
    # Simplified gravity turn calculation
    initial_alt = initial_altitude
    current_alt = initial_alt
    
    while current_alt < final_inclination * 10000:  # Arbitrary condition
        # Ballistic trajectory under constant gravity
        t = 0.1
        h = current_alt + escape_velocity * t - 0.5 * gravity * t**2
        v = escape_velocity - gravity * t
        
        points.append(Vector3D(0, 0, h))
        current_alt = h
        
        if v < 100:  # Stop when velocity drops too low
            break
    
    return points

def rendezvous_landing_site(
    target_pos: Vector3D,
    initial_altitude: float,
    landing_site_radius: float = 0.0
) -> Orbit:
    """
    Create orbit for rendezvous and landing approach
    """
    # Low circular orbit for rendezvous
    rendezvous_alt = max(100000, landing_site_radius * 2)  # At least 100km
    
    orbit = Orbit(
        semi_major_axis=initial_altitude + rendezvous_alt,
        eccentricity=0.0,  # Circular
        inclination=0,
        longitude_ascending=0,
        argument_periapsis=0,
        true_anomaly=0,
        central_body_mass=5.972e24,  # Earth
        central_body_radius=6371000
    )
    
    return orbit

def moon_transfer_window(
    earth_mass: float,
    moon_mass: float,
    moon_orbital_radius: float,
    simulation_start: float
) -> dict:
    """
    Calculate optimal Moon transfer windows
    """
    # Synodic period (time between favorable launch windows)
    t_synodic = 1 / abs(1/math.sqrt(G * earth_mass / moon_orbital_radius**3) - 
                        1/math.sqrt(G * moon_mass / moon_orbital_radius**3))
    
    # Next optimal window
    next_window = simulation_start + t_synodic * 0.5  # Rough approximation
    
    return {
        "synodic_period": t_synodic,
        "next_window": next_window,
        "window_duration": 3600 * 12,  # 12 hours of good transfer
        "escape_velocity_at_moon": math.sqrt(2 * G * earth_mass / moon_orbital_radius)
    }