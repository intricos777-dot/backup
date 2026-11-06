# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Mathematical Physics Foundations for Aerospace Simulation
Contains both standard physics and theoretical exotic propulsion models
"""

import math
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple, List

# Physical Constants
G = 6.67430e-11  # Gravitational constant (m^3 kg^-1 s^-2)
c = 299792458.0  # Speed of light (m/s)
EARTH_MASS = 5.972e24  # Earth mass (kg)
EARTH_RADIUS = 6.371e6  # Earth radius (m)
MOON_MASS = 7.342e22
MOON_RADIUS = 1.737e6

@dataclass
class Vector3D:
    """3D vector for position, velocity, force calculations"""
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    
    def __add__(self, other):
        return Vector3D(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other):
        return Vector3D(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar):
        return Vector3D(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def __rmul__(self, scalar):
        return self.__mul__(scalar)
    
    def __neg__(self):
        return Vector3D(-self.x, -self.y, -self.z)
    
    def magnitude(self) -> float:
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)
    
    def normalized(self) -> 'Vector3D':
        mag = self.magnitude()
        if mag == 0:
            return Vector3D()
        return self * (1.0 / mag)
    
    def cross(self, other: 'Vector3D') -> 'Vector3D':
        """Cross product"""
        return Vector3D(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )
    
    def dot(self, other: 'Vector3D') -> float:
        """Dot product"""
        return self.x * other.x + self.y * other.y + self.z * other.z

@dataclass
class GravitationalField:
    """Standard gravitational field model"""
    source_mass: float
    position: Vector3D
    
    def gravity_acceleration(self, test_position: Vector3D) -> Vector3D:
        """Calculate gravitational acceleration at a point"""
        r_vec = test_position - self.position
        r_mag = r_vec.magnitude()
        
        if r_mag == 0:
            return Vector3D()
        
        # F = GM/r^2, a = F/m_test
        a_mag = G * self.source_mass / (r_mag ** 2)
        return r_vec.normalized() * (-a_mag)

@dataclass
class ExoticGravityEffect:
    """
    Theoretical antigravity/gravity manipulation model
    NOTE: This is purely speculative/fictional for educational purposes
    Based on concepts like negative mass, dark energy, or exotic coupling
    """
    coupling_strength: float  # Dimensionless coupling parameter
    energy_density: float     # Energy density in J/m^3
    symmetry_violation: bool  # If True, represents CP violation effects
    
    def effective_gravity_modification(self, local_curvature: float) -> float:
        """
        Returns modification factor to gravitational acceleration
        Values < 1.0 reduce gravity, > 1.0 increase it
        """
        # Theoretical model: g_eff = g * (1 - alpha * beta)
        # Where alpha is coupling strength, beta is energy density factor
        base_modification = 1.0 - self.coupling_strength * (
            self.energy_density / 1e20  # Normalized to cosmological constant scale
        )
        
        if self.symmetry_violation:
            # Add CPT violation effect (purely theoretical)
            base_modification *= (1 - 0.1 * local_curvature)
        
        return max(0.0, base_modification)  # No negative gravity

class PropulsionType(Enum):
    CHEMICAL = "chemical"
    ION = "ion"
    FUSION = "fusion"
    ANTIMATTER = "antimatter"
    EXOTIC_GRAVITY = "exotic_gravity"
    SPACETIME_MANIPULATION = "spacetime_manipulation"

@dataclass
class PropulsionSystem:
    """Generic propulsion system model"""
    propulsion_type: PropulsionType
    thrust: float  # Newtons
    specific_impulse: float  # seconds
    power: float  # Watts
    mass_flow_rate: float  # kg/s
    exotic_parameters: Optional[ExoticGravityEffect] = None
    
    def exhaust_velocity(self) -> float:
        """Calculate exhaust velocity from specific impulse"""
        return self.specific_impulse * 9.81  # v = Isp * g0
    
    def fuel_consumption_rate(self) -> float:
        """Calculate fuel consumption rate (kg/s)"""
        return self.thrust / self.exhaust_velocity()
    
    def effective_thrust(self, gravity_env: float = 1.0) -> float:
        """Calculate thrust modified by gravitational environment"""
        if self.exotic_parameters:
            mod = self.exotic_parameters.effective_gravity_modification(gravity_env)
            return self.thrust * mod
        return self.thrust