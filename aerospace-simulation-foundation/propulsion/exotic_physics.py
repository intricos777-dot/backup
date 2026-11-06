# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Exotic Propulsion Framework
Theoretical models for antigravity and exotic physics for educational/simulation purposes
DISCLAIMER: All concepts are speculative and not based on verified physics

Integration with Atmospheric Flight:
- Antigravity assist for VTOL takeoff/landing
- Hybrid propulsion modes (conventional + exotic)
- Energy management for combined systems
"""

import math
from dataclasses import dataclass, field
from typing import Optional, Tuple, List, Callable, Dict
from enum import Enum
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D
from physics import FlightPhase, RotorType
from core.config import STANDARD_GRAVITY

class ExoticEffect(Enum):
    """Types of hypothetical gravitational manipulation effects"""
    GRAVITY_LOWERING = "gravity_lowering"      # Reduce local gravity
    GRAVITY_LIFTING = "gravity_lifting"        # Negative effective gravity
    NEGATIVE_MASS = "negative_mass"            # Exotic matter simulation
    SPACETIME_CURVATURE = "spacetime_curvature" # Metric engineering
    DARK_ENERGY_MANIPULATION = "dark_energy"   # False vacuum effects
    DIMENSIONAL_SHIFT = "dimensional_shift"    # Kaluza-Klein theory

@dataclass
class CasimirEffectConfig:
    """Configuration for Casimir effect-based propulsion"""
    plate_separation: float  # meters between plates
    plate_area: float        # m^2
    frequency_cutoff: float  # Hz
    
    def pressure_difference(self) -> float:
        """Casimir pressure between plates (Pascals)"""
        # P = π²ħc / (240 a⁴)
        h_bar = 1.0545718e-34  # Reduced Planck constant
        c = 299792458.0         # Speed of light
        a = self.plate_separation
        
        if a == 0:
            return 0
            
        pressure = (math.pi**2 * h_bar * c) / (240 * a**4)
        return pressure
    
    def theoretical_thrust(self) -> float:
        """Theoretical thrust from Casimir effect (purely speculative)"""
        pressure = self.pressure_difference()
        return abs(pressure) * self.plate_area

@dataclass
class EMDriveConfiguration:
    """RF resonant cavity thruster configuration (highly speculative)"""
    frequency: float       # MHz
    power: float           # Watts
    quality_factor: float  # Q factor
    cavity_volume: float   # m^3
    
    def predicted_thrust(self) -> float:
        """Highly speculative thrust estimate based on controversial claims"""
        # NOTE: EM drives violate conservation of momentum
        # This is purely for simulation/educational purposes
        efficiency_factor = 0.0001  # Arbitrary - not physically valid
        return self.power * efficiency_factor

@dataclass
class AntigravityFieldConfiguration:
    """Model for antigravity field generation"""
    field_strength: float       # Coupling parameter to gravity
    energy_density: float       # J/m^3 of field
    confinement_radius: float   # m - effective field radius
    power_source: str           # "exotic_matter", "zero_point", "technical"
    stability: float            # 0-1 scale
    
    def effective_mass_reduction(self, object_mass: float) -> float:
        """Calculate effective weight reduction"""
        reduction_factor = max(0, 1 - self.field_strength)
        return object_mass * reduction_factor
    
    def thrust_available(self, vehicle_mass: float) -> float:
        """Theoretical thrust from gravity cancellation"""
        # Assumes field can cancel weight completely
        weight = vehicle_mass * STANDARD_GRAVITY
        return weight * abs(self.field_strength)
    
    def energy_requirement(self, time: float) -> float:
        """Energy required to maintain field"""
        volume = (4/3) * math.pi * self.confinement_radius**3
        return self.energy_density * volume * time

@dataclass
class WarpFieldConfiguration:
    """Alcubierre-type warp field (extremely speculative)"""
    warp_factor: float        # 0 = normal space, 1 = full warp
    bubble_radius: float      # m
    wall_thickness: float     # m
    exotic_energy_required: float  # J (requires negative energy)
    
    def space_compression(self) -> float:
        """Compression ratio in front of bubble"""
        return 1 - self.warp_factor * 0.5
    
    def space_expansion(self) -> float:
        """Expansion ratio behind bubble"""
        return 1 + self.warp_factor * 0.5
    
    def apparent_acceleration(self) -> float:
        """Apparent acceleration without expending fuel"""
        # Purely theoretical - would require exotic matter
        c = 299792458.0
        return self.warp_factor * c / 100  # Highly speculative
    
    def exotic_matter_required(self) -> float:
        """Negative energy density required (would be negative value)"""
        return -self.exotic_energy_required

@dataclass
class GravityShieldConfiguration:
    """Model for gravity shielding/repulsion"""
    shield_strength: float       # Relative to Earth gravity (g)
    active_area: float           # m^2
    power_consumption: float     # Watts
    
    def lift_capacity(self) -> float:
        """Mass that can be lifted (kg)"""
        return self.shield_strength * self.active_area * 100  # kg
    
    def gravity_reduction_zone(self, distance: float) -> float:
        """Gravity reduction factor at given distance from shield"""
        if distance >= self.active_area**0.5:
            return 1.0
        falloff = 1 - math.exp(-distance / (self.active_area**0.5 / 2))
        return 1.0 - falloff * self.shield_strength

class ExoticPropulsionSimulator:
    """
    Simulator for exotic propulsion concepts
    Used for theoretical analysis and educational purposes
    """
    
    def __init__(self):
        self.effects_applied: List[Tuple[ExoticEffect, dict]] = []
        
    def add_gravity_lowering(self, field_strength: float = 0.5, 
                             energy_density: float = 1e15) -> AntigravityFieldConfiguration:
        """Add a gravity-lowering field effect"""
        config = AntigravityFieldConfiguration(
            field_strength=field_strength,
            energy_density=energy_density,
            confinement_radius=10.0,
            power_source="technical",
            stability=0.3
        )
        self.effects_applied.append((
            ExoticEffect.GRAVITY_LOWERING, 
            {"config": config, "active": True}
        ))
        return config
    
    def add_warp_field(self, warp_factor: float = 0.1, 
                       bubble_radius: float = 100.0) -> WarpFieldConfiguration:
        """Add a warp field configuration"""
        config = WarpFieldConfiguration(
            warp_factor=warp_factor,
            bubble_radius=bubble_radius,
            wall_thickness=10.0,
            exotic_energy_required=1e20 * warp_factor  # Extremely high requirement
        )
        self.effects_applied.append((
            ExoticEffect.SPACETIME_CURVATURE,
            {"config": config, "active": True}
        ))
        return config
    
    def calculate_net_effects(self, vehicle_mass: float, 
                              altitude: float = 0) -> dict:
        """Calculate combined effects on vehicle"""
        results = {
            "effective_gravity": vehicle_mass * STANDARD_GRAVITY,
            "net_thrust": 0.0,
            "energy_consumption": 0.0,
            "exotic_matter_required": 0.0
        }
        
        for effect, params in self.effects_applied:
            if not params.get("active", False):
                continue
                
            config = params["config"]
            
            if effect == ExoticEffect.GRAVITY_LOWERING:
                reduction = config.effective_mass_reduction(vehicle_mass)
                results["effective_gravity"] -= (vehicle_mass - reduction) * STANDARD_GRAVITY
                results["net_thrust"] += config.thrust_available(vehicle_mass)
                results["energy_consumption"] += config.energy_requirement(1.0)
                
            elif effect == ExoticEffect.SPACETIME_CURVATURE:
                warp_config = config
                results["net_thrust"] += warp_config.apparent_acceleration() * vehicle_mass
                results["exotic_matter_required"] += abs(warp_config.exotic_matter_required())
        
        return results
    
    def simulate_flight_profile(self, initial_mass: float, 
                                duration: float = 600) -> dict:
        """
        Simulate a flight profile using exotic propulsion
        Returns detailed trajectory information
        """
        timeline = []
        current_mass = initial_mass
        
        effects = self.calculate_net_effects(current_mass)
        
        for t in range(0, int(duration), 10):
            # Simplified simulation
            altitude_change = effects["net_thrust"] / current_mass * t * 0.1
            energy_used = effects["energy_consumption"] * 0.01
            
            timeline.append({
                "time": t,
                "altitude": alt * 100,  # meters
                "velocity": effects["net_thrust"] / current_mass * t,
                "energy_consumed": energy_used,
                "effective_weight": effects["effective_gravity"]
            })
        
        return {
            "timeline": timeline,
            "total_energy": effects["energy_consumption"] * duration,
            "exotic_matter_required": effects["exotic_matter_required"],
            "theoretical_feasibility": self._assess_feasibility()
        }
    
    def _assess_feasibility(self) -> dict:
        """Assess theoretical feasibility (for educational purposes)"""
        return {
            "physics_violations": ["Conservation of momentum", "Energy conservation"],
            "current_status": "No experimental evidence",
            "theoretical_basis": "Highly speculative",
            "recommended_use": "Science fiction, education, theoretical research"
        }

# Convenience function for creating hypothetical antigravity craft
def create_antigravity_craft(
    vehicle_mass: float = 5000,
    desired_lift: float = None
) -> dict:
    """
    Create antigravity craft configuration
    Returns theoretical parameters
    """
    if desired_lift is None:
        desired_lift = vehicle_mass * STANDARD_GRAVITY
    
    # Calculate required field strength
    required_field = desired_lift / (vehicle_mass * STANDARD_GRAVITY)
    
    config = {
        "vehicle_mass": vehicle_mass,
        "required_field_strength": min(required_field, 1.0),
        "energy_per_second": required_field * vehicle_mass * STANDARD_GRAVITY * 1000,
        "theoretical_status": "Not physically possible with current understanding",
        "key_assumptions": [
            "Gravitomagnetic effects can be controlled",
            "Negative energy density can be generated",
            "Field confinement is possible"
        ]
    }
    
    return config

# Export main configurations
def get_exotic_propulsion_catalog() -> dict:
    """Catalog of exotic propulsion concepts with parameters"""
    return {
        "antigravity_reactor_mk1": {
            "type": "antigravity",
            "description": "Basic gravity cancellation system",
            "parameters": {
                "field_strength": 0.9,
                "power_required_kw": 50000,
                "mass_neutralization": 0.85
            },
            "theoretical_issues": [
                "Violates equivalence principle",
                "Requires negative mass/energy"
            ]
        },
        "warp_drive_alpha": {
            "type": "spacetime_manipulation",
            "description": "Alcubierre-style warp bubble",
            "parameters": {
                "warp_factor": 0.5,
                "bubble_size_m": 1000,
                "exotic_energy_joules": 1e22
            },
            "theoretical_issues": [
                "Requires exotic matter with negative energy density",
                "Energy requirements exceed stellar output"
            ]
        }
    }


# ============================================================================
# Atmospheric Flight Integration
# ============================================================================

class HybridPropulsionMode(Enum):
    """Hybrid propulsion modes combining conventional and exotic"""
    CONVENTIONAL_ONLY = "conventional_only"
    ANTIGRAVITY_ASSIST_TAKEOFF = "antigravity_assist_takeoff"
    ANTIGRAVITY_ASSIST_LANDING = "antigravity_assist_landing"
    ANTIGRAVITY_HOVER = "antigravity_hover"
    ANTIGRAVITY_TRANSITION = "antigravity_transition"
    FULL_EXOTIC = "full_exotic"
    EMERGENCY_EXOTIC = "emergency_exotic"


@dataclass
class HybridPropulsionConfig:
    """Configuration for hybrid conventional/exotic propulsion"""
    # Conventional propulsion
    max_conventional_thrust: float = 50000  # N
    conventional_isp: float = 300  # seconds
    conventional_power: float = 1e6  # Watts
    
    # Exotic propulsion
    antigravity_max_field: float = 0.3  # Max 30% gravity reduction
    antigravity_energy_density: float = 1e15  # J/m^3
    antigravity_power_per_g: float = 1e6  # W per g reduction
    
    # Integration
    field_confinement_radius: float = 5.0  # m
    field_ramp_time: float = 2.0  # seconds to full field
    max_sustained_time: float = 300.0  # seconds at max field
    
    # Safety
    max_field_gradient: float = 0.1  # g/m
    stability_margin: float = 0.2  # 20% margin
    
    def energy_for_field(self, field_strength: float, duration: float) -> float:
        """Energy required for antigravity field"""
        volume = (4/3) * math.pi * self.field_confinement_radius**3
        return self.antigravity_energy_density * volume * field_strength * duration


@dataclass
class AntigravityAssistProfile:
    """Profile for antigravity assist during specific flight phases"""
    phase: FlightPhase
    target_field_strength: float  # 0-1
    ramp_up_time: float  # seconds
    hold_time: float  # seconds
    ramp_down_time: float  # seconds
    priority: int  # Higher = more priority
    
    def get_field_at_time(self, t: float) -> float:
        """Get field strength at time t within profile"""
        if t < self.ramp_up_time:
            return self.target_field_strength * (t / self.ramp_up_time)
        elif t < self.ramp_up_time + self.hold_time:
            return self.target_field_strength
        elif t < self.ramp_up_time + self.hold_time + self.ramp_down_time:
            t_down = t - self.ramp_up_time - self.hold_time
            return self.target_field_strength * (1.0 - t_down / self.ramp_down_time)
        return 0.0


class AtmosphericExoticIntegrator:
    """
    Integrates exotic propulsion with atmospheric flight dynamics
    Handles antigravity assist, field-atmosphere interaction, and energy management
    """
    
    def __init__(self, config: HybridPropulsionConfig = None):
        self.config = config or HybridPropulsionConfig()
        self.simulator = ExoticPropulsionSimulator()
        self.current_mode = HybridPropulsionMode.CONVENTIONAL_ONLY
        self.active_profiles: List[AntigravityAssistProfile] = []
        self.field_strength = 0.0
        self.field_energy_remaining = 0.0
        self.total_exotic_energy_used = 0.0
        
        # Atmospheric interaction parameters
        self.atmosphere_coupling = 0.01  # Field-atmosphere interaction coefficient
        self.ionization_threshold = 1e6  # V/m - field strength for air ionization
        
    def set_mode(self, mode: HybridPropulsionMode):
        """Set hybrid propulsion mode"""
        self.current_mode = mode
        
        # Activate appropriate profiles
        self.active_profiles.clear()
        
        if mode == HybridPropulsionMode.ANTIGRAVITY_ASSIST_TAKEOFF:
            self.active_profiles.append(AntigravityAssistProfile(
                phase=FlightPhase.VERTICAL_TAKEOFF,
                target_field_strength=self.config.antigravity_max_field,
                ramp_up_time=2.0,
                hold_time=10.0,
                ramp_down_time=5.0,
                priority=10
            ))
        elif mode == HybridPropulsionMode.ANTIGRAVITY_ASSIST_LANDING:
            self.active_profiles.append(AntigravityAssistProfile(
                phase=FlightPhase.VERTICAL_LANDING,
                target_field_strength=self.config.antigravity_max_field * 1.5,  # More for landing
                ramp_up_time=5.0,
                hold_time=30.0,
                ramp_down_time=2.0,
                priority=10
            ))
        elif mode == HybridPropulsionMode.ANTIGRAVITY_HOVER:
            self.active_profiles.append(AntigravityAssistProfile(
                phase=FlightPhase.HOVER,
                target_field_strength=self.config.antigravity_max_field * 0.5,
                ramp_up_time=3.0,
                hold_time=300.0,
                ramp_down_time=3.0,
                priority=5
            ))
        elif mode == HybridPropulsionMode.ANTIGRAVITY_TRANSITION:
            self.active_profiles.append(AntigravityAssistProfile(
                phase=FlightPhase.TRANSITION,
                target_field_strength=self.config.antigravity_max_field,
                ramp_up_time=2.0,
                hold_time=20.0,
                ramp_down_time=10.0,
                priority=8
            ))
        elif mode == HybridPropulsionMode.FULL_EXOTIC:
            self.active_profiles.append(AntigravityAssistProfile(
                phase=FlightPhase.HOVER,
                target_field_strength=1.0,
                ramp_up_time=1.0,
                hold_time=600.0,
                ramp_down_time=1.0,
                priority=10
            ))
    
    def update(self, dt: float, phase: FlightPhase, vehicle_mass: float, 
               altitude: float, battery_energy: float) -> Dict:
        """
        Update exotic propulsion state
        Returns current effects and energy consumption
        """
        # Update active profiles
        current_field = 0.0
        for profile in self.active_profiles:
            if profile.phase == phase:
                # Simplified: assume profile time tracked externally
                profile_time = getattr(profile, '_elapsed', 0)
                profile._elapsed = profile_time + dt
                current_field = max(current_field, profile.get_field_at_time(profile_time))
        
        # Limit field strength
        current_field = min(current_field, self.config.antigravity_max_field)
        self.field_strength = current_field
        
        # Calculate energy consumption
        if current_field > 0:
            energy_rate = self.config.antigravity_power_per_g * current_field
            energy_used = energy_rate * dt
            
            # Check battery
            if battery_energy >= energy_used:
                self.field_energy_remaining -= energy_used
                self.total_exotic_energy_used += energy_used
            else:
                # Not enough energy - reduce field
                available_field = battery_energy / (self.config.antigravity_power_per_g * dt)
                current_field = max(0, available_field)
                self.field_strength = current_field
                energy_used = battery_energy
                self.field_energy_remaining = 0
                self.total_exotic_energy_used += energy_used
        
        # Calculate effects
        effects = self.simulator.calculate_net_effects(vehicle_mass, altitude)
        
        # Apply field strength scaling
        effects["effective_gravity"] = vehicle_mass * STANDARD_GRAVITY * (1 - current_field)
        effects["net_thrust"] = effects["net_thrust"] * current_field
        effects["energy_consumption"] = energy_used if current_field > 0 else 0
        
        # Atmospheric interaction effects
        density, _, _, _ = self._get_atmosphere(altitude)
        if density > 0 and current_field > self.ionization_threshold * 1e-6:
            # Field ionizes air - creates plasma sheath, additional drag
            ionization_factor = current_field / (self.ionization_threshold * 1e-6)
            effects["plasma_drag_increase"] = ionization_factor * 0.1  # 10% drag increase at threshold
            effects["thermal_load"] = ionization_factor * 1000  # W/m^2
        else:
            effects["plasma_drag_increase"] = 0.0
            effects["thermal_load"] = 0.0
        
        # Ground effect enhancement
        if altitude < 10.0 and current_field > 0:
            # Antigravity field enhances ground effect
            ground_enhancement = (10.0 - altitude) / 10.0 * current_field * 0.2
            effects["effective_gravity"] *= (1 - ground_enhancement)
        
        effects["field_strength"] = current_field
        effects["mode"] = self.current_mode.value
        
        return effects
    
    def _get_atmosphere(self, altitude: float) -> Tuple[float, float, float, float]:
        """Get atmospheric properties"""
        from physics import get_atmospheric_properties
        return get_atmospheric_properties(altitude)
    
    def get_takeoff_assist(self, vehicle_mass: float, altitude: float) -> Dict:
        """Get antigravity assist parameters for takeoff"""
        # Maximum assist at ground, tapering to zero at transition altitude
        transition_alt = 50.0  # m
        if altitude >= transition_alt:
            field = 0.0
        else:
            field = self.config.antigravity_max_field * (1.0 - altitude / transition_alt)
        
        weight_reduction = vehicle_mass * STANDARD_GRAVITY * field
        power_required = self.config.antigravity_power_per_g * field
        
        return {
            "field_strength": field,
            "weight_reduction_n": weight_reduction,
            "weight_reduction_percent": field * 100,
            "power_required_w": power_required,
            "conventional_thrust_saved": weight_reduction,
            "energy_per_meter": power_required / max(0.1, 5.0)  # Assuming 5 m/s climb
        }
    
    def get_landing_assist(self, vehicle_mass: float, altitude: float,
                           descent_rate: float) -> Dict:
        """Get antigravity assist parameters for landing"""
        # Increase assist near ground for soft touchdown
        if altitude < 2.0:
            field = min(self.config.antigravity_max_field * 2, 0.8)
        elif altitude < 10.0:
            field = self.config.antigravity_max_field * 1.5
        else:
            field = self.config.antigravity_max_field * (10.0 - altitude) / 10.0
        
        field = max(0, field)
        weight_reduction = vehicle_mass * STANDARD_GRAVITY * field
        
        # Target descent rate with assist
        effective_weight = vehicle_mass * STANDARD_GRAVITY - weight_reduction
        required_thrust = effective_weight + vehicle_mass * abs(descent_rate) * 0.5
        
        return {
            "field_strength": field,
            "weight_reduction_n": weight_reduction,
            "effective_weight_n": effective_weight,
            "required_thrust_n": required_thrust,
            "power_required_w": self.config.antigravity_power_per_g * field,
            "touchdown_velocity_reduction": field * 2.0  # m/s
        }
    
    def get_transition_assist(self, vehicle_mass: float, airspeed: float,
                              altitude: float) -> Dict:
        """Get antigravity assist during hover-to-forward transition"""
        # Assist during lift deficit in transition
        transition_speed = 30.0  # m/s
        if airspeed < transition_speed:
            # More assist at low speed (high lift deficit)
            field = self.config.antigravity_max_field * (1.0 - airspeed / transition_speed)
        else:
            field = 0.0
        
        lift_deficit = vehicle_mass * STANDARD_GRAVITY * field
        
        return {
            "field_strength": field,
            "lift_assist_n": lift_deficit,
            "power_required_w": self.config.antigravity_power_per_g * field,
            "transition_margin_improvement": field * 100  # %
        }
    
    def estimate_mission_energy(self, mission_profile: Dict) -> Dict:
        """Estimate total exotic energy for a mission"""
        # Mission profile: dict with phases and durations
        total_energy = 0.0
        phase_breakdown = {}
        
        for phase_name, duration in mission_profile.items():
            if phase_name == "takeoff":
                field = self.config.antigravity_max_field
            elif phase_name == "hover":
                field = self.config.antigravity_max_field * 0.5
            elif phase_name == "transition":
                field = self.config.antigravity_max_field
            elif phase_name == "landing":
                field = self.config.antigravity_max_field * 1.5
            else:
                field = 0.0
            
            if field > 0:
                energy = self.config.energy_for_field(field, duration)
                total_energy += energy
                phase_breakdown[phase_name] = energy
        
        return {
            "total_exotic_energy_j": total_energy,
            "total_exotic_energy_wh": total_energy / 3600,
            "phase_breakdown_wh": {k: v/3600 for k, v in phase_breakdown.items()},
            "battery_fraction": total_energy / 500e6 if total_energy > 0 else 0  # Assuming 500 MJ battery
        }


def create_vtol_hybrid_config(vehicle_type: str = "evtol") -> HybridPropulsionConfig:
    """Create hybrid propulsion config for VTOL type"""
    configs = {
        "evtol": HybridPropulsionConfig(
            max_conventional_thrust=50000,
            conventional_isp=300,
            conventional_power=500000,
            antigravity_max_field=0.25,
            antigravity_energy_density=5e14,
            antigravity_power_per_g=500000,
            field_confinement_radius=4.0,
            field_ramp_time=2.0,
            max_sustained_time=180.0
        ),
        "tiltrotor": HybridPropulsionConfig(
            max_conventional_thrust=100000,
            conventional_isp=350,
            conventional_power=2000000,
            antigravity_max_field=0.2,
            antigravity_energy_density=1e15,
            antigravity_power_per_g=1000000,
            field_confinement_radius=6.0,
            field_ramp_time=3.0,
            max_sustained_time=300.0
        ),
        "ducted_fan": HybridPropulsionConfig(
            max_conventional_thrust=80000,
            conventional_isp=280,
            conventional_power=1500000,
            antigravity_max_field=0.3,
            antigravity_energy_density=8e14,
            antigravity_power_per_g=800000,
            field_confinement_radius=3.0,
            field_ramp_time=1.5,
            max_sustained_time=120.0
        ),
        "flying_car": HybridPropulsionConfig(
            max_conventional_thrust=30000,
            conventional_isp=250,
            conventional_power=300000,
            antigravity_max_field=0.4,
            antigravity_energy_density=2e15,
            antigravity_power_per_g=300000,
            field_confinement_radius=2.5,
            field_ramp_time=1.0,
            max_sustained_time=60.0
        )
    }
    
    return configs.get(vehicle_type, configs["evtol"])


# Predefined assist profiles for standard operations
STANDARD_TAKEOFF_PROFILE = AntigravityAssistProfile(
    phase=FlightPhase.VERTICAL_TAKEOFF,
    target_field_strength=0.3,
    ramp_up_time=2.0,
    hold_time=15.0,
    ramp_down_time=5.0,
    priority=10
)

STANDARD_LANDING_PROFILE = AntigravityAssistProfile(
    phase=FlightPhase.VERTICAL_LANDING,
    target_field_strength=0.5,
    ramp_up_time=5.0,
    hold_time=30.0,
    ramp_down_time=2.0,
    priority=10
)

STANDARD_TRANSITION_PROFILE = AntigravityAssistProfile(
    phase=FlightPhase.TRANSITION,
    target_field_strength=0.25,
    ramp_up_time=2.0,
    hold_time=20.0,
    ramp_down_time=10.0,
    priority=8
)

EMERGENCY_HOVER_PROFILE = AntigravityAssistProfile(
    phase=FlightPhase.HOVER,
    target_field_strength=0.8,
    ramp_up_time=0.5,
    hold_time=60.0,
    ramp_down_time=1.0,
    priority=100
)