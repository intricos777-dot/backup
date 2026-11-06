# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Configuration and constants for aerospace simulation
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import math

# Environmental Constants
STANDARD_GRAVITY = 9.80665  # m/s^2
EARTH_RADIUS = 6371000  # meters
EARTH_MASS = 5.972e24  # kg
MOON_RADIUS = 1737000  # meters
MARS_RADIUS = 3389500  # meters
JUPITER_RADIUS = 69911000  # meters

# Atmospheric Model
@dataclass
class AtmosphericLayer:
    name: str
    altitude_min: float  # meters
    altitude_max: float  # meters
    temperature: float  # Kelvin
    pressure: float  # Pascals
    density: float  # kg/m^3
    lapse_rate: float  # K/m

# Standard atmosphere layers (up to 86km)
STANDARD_ATMOSPHERE = [
    AtmosphericLayer("Troposphere", 0, 11000, 288.15, 101325, 1.225, -0.0065),
    AtmosphericLayer("Stratosphere", 11000, 20000, 216.65, 22632, 0.3646, 0),
    AtmosphericLayer("Stratosphere", 20000, 32000, 216.65, 5474.9, 0.08803, 0.001),
    AtmosphericLayer("Stratosphere", 32000, 47000, 228.65, 868.02, 0.01322, 0.0028),
    AtmosphericLayer("Stratosphere", 47000, 51000, 270.65, 110.91, 0.002038, 0),
    AtmosphericLayer("Mesosphere", 51000, 71000, 270.65, 6.166, 0.0003956, -0.0028),
    AtmosphericLayer("Mesosphere", 71000, 84852, 214.65, 0.3659, 0.0000579, -0.002),
]

@dataclass
class CelestialBody:
    name: str
    radius: float  # meters
    mass: float  # kg
    gravity: float  # m/s^2
    escape_velocity: float  # m/s
    atmosphere_layers: List[AtmosphericLayer] = field(default_factory=list)
    
    @classmethod
    def earth(cls):
        return cls(
            name="Earth",
            radius=EARTH_RADIUS,
            mass=EARTH_MASS,
            gravity=9.80665,
            escape_velocity=11186,
            atmosphere_layers=STANDARD_ATMOSPHERE
        )
    
    @classmethod
    def moon(cls):
        return cls(
            name="Moon",
            radius=MOON_RADIUS,
            mass=7.342e22,
            gravity=1.625,
            escape_velocity=2380
        )
    
    @classmethod
    def mars(cls):
        return cls(
            name="Mars",
            radius=MARS_RADIUS,
            mass=6.39e23,
            gravity=3.72076,
            escape_velocity=5027
        )

@dataclass
class RocketStage:
    name: str
    mass: float  # kg (dry mass)
    fuel_mass: float  # kg
    thrust: float  # N
    specific_impulse: float  # seconds
    engines: int = 1
    engine_type: str = "liquid"

@dataclass
class RocketConfiguration:
    name: str
    stages: List[RocketStage]
    payload_mass: float  # kg
    
    @property
    def dry_mass(self) -> float:
        return sum(stage.mass for stage in self.stages) + self.payload_mass
    
    @property
    def fuel_mass(self) -> float:
        return sum(stage.fuel_mass for stage in self.stages)
    
    def total_mass(self) -> float:
        return self.dry_mass + self.fuel_mass
    
    def get_stage(self, index: int) -> Optional[RocketStage]:
        if 0 <= index < len(self.stages):
            return self.stages[index]
        return None

# Exotic Propulsion Parameters (theoretical)
@dataclass
class ExoticPropulsionConfig:
    """
    Configuration for exotic/antigravity propulsion systems
    These are speculative models for educational/simulation purposes
    """
    coupling_strength: float = 0.0  # -1.0 to 1.0 effect on gravity
    energy_requirement: float = 0.0  # Joules for 1g gravitational manipulation
    spacetime_warp_factor: float = 0.0  # 0 = normal, 1 = warp factor
    negative_energy_density: float = 0.0  # exotic matter requirement in J/m^3
    stability_factor: float = 0.0  # system stability (0-1)
    power_consumption: float = 0.0  # Watts
    
    def effective_thrust(self, base_thrust: float) -> float:
        """Calculate thrust modified by exotic effects"""
        # Gravity manipulation adds effective acceleration
        return base_thrust * (1 + abs(self.coupling_strength) * 10)
    
    def energy_cost(self, delta_v: float, vehicle_mass: float) -> float:
        """Calculate energy required for maneuver using exotic propulsion"""
        # Delta-v maneuver energy: 0.5 * m * v^2
        base_energy = 0.5 * vehicle_mass * delta_v**2
        
        # Reduced cost due to spacetime manipulation
        efficiency = 1.0 - self.spacetime_warp_factor * 0.9
        return base_energy * efficiency

# Simulation Parameters
@dataclass
class SimulationParams:
    time_step: float = 0.01  # seconds
    max_time: float = 10000.0  # seconds to simulate
    integrator: str = "rk4"  # Runge-Kutta 4th order
    track_position: bool = True
    track_velocity: bool = True
    track_fuel: bool = True
    atmospheric_modeling: bool = True
    relativistic_effects: bool = False

# Example Earth-to-Lunar Transfer Vehicle Configuration
EARTH_TO_MOON_ETL = RocketConfiguration(
    name="Earth-to-Moon Transfer Vehicle",
    stages=[
        RocketStage(
            name="First Stage (Lunar Module Ascent)",
            mass=4400,
            fuel_mass=8200,
            thrust=33000,
            specific_impulse=310
        ),
    ],
    payload_mass=0  # Payload integrated into spacecraft
)


# ============================================================================
# VTOL / Flying Car Configurations
# ============================================================================

@dataclass
class BatteryConfig:
    """Battery configuration for electric VTOL"""
    chemistry: str = "Li-ion"  # Li-ion, Li-S, solid-state
    specific_energy: float = 250.0  # Wh/kg
    energy_density: float = 650.0  # Wh/L
    max_charge_rate: float = 2.0  # C-rate
    max_discharge_rate: float = 10.0  # C-rate
    nominal_voltage: float = 400.0  # V
    cell_count: int = 96
    mass: float = 300.0  # kg
    
    @property
    def capacity_wh(self) -> float:
        return self.specific_energy * self.mass
    
    @property
    def capacity_joules(self) -> float:
        return self.capacity_wh * 3600
    
    @property
    def max_power(self) -> float:
        return self.capacity_wh * self.max_discharge_rate * 1000  # Watts


@dataclass
class MotorConfig:
    """Electric motor configuration"""
    motor_type: str = "PMSM"  # PMSM, induction, axial flux
    max_power: float = 200000  # W
    max_torque: float = 500  # Nm
    max_rpm: float = 10000
    efficiency: float = 0.95
    mass: float = 25.0  # kg
    kv_rating: float = 100  # RPM/V
    peak_efficiency_rpm: float = 6000


@dataclass
class RotorSpec:
    """Rotor/propeller specification for VTOL"""
    count: int = 1
    diameter: float = 1.0  # meters
    chord: float = 0.1  # meters
    blades: int = 2
    solidity: float = 0.08
    max_rpm: float = 6000
    max_collective_deg: float = 20.0
    max_cyclic_deg: float = 10.0
    tilt_min_deg: float = 0.0
    tilt_max_deg: float = 90.0
    position_x: float = 0.0
    position_y: float = 0.0
    position_z: float = 0.0
    airfoil: str = "NACA_0012"
    
    @property
    def radius(self) -> float:
        return self.diameter / 2.0
    
    @property
    def disk_area(self) -> float:
        return math.pi * self.radius**2


@dataclass
class WingSpec:
    """Wing specification for VTOL"""
    area: float = 10.0  # m²
    span: float = 5.0  # m
    chord: float = 2.0  # m
    aspect_ratio: float = 0.0
    sweep_deg: float = 0.0
    dihedral_deg: float = 0.0
    incidence_deg: float = 0.0
    airfoil: str = "VR12"
    has_flaps: bool = False
    flap_area_ratio: float = 0.2
    max_flap_deg: float = 40.0
    
    def __post_init__(self):
        if self.aspect_ratio == 0.0 and self.span > 0:
            self.aspect_ratio = self.span**2 / self.area


@dataclass
class ControlSurfaceSpec:
    """Control surface specification"""
    name: str
    area: float
    span: float
    chord: float
    hinge_line_x: float  # Fraction of chord
    max_deflection_deg: float = 25.0
    effectiveness: float = 1.0
    position_x: float = 0.0
    position_y: float = 0.0
    position_z: float = 0.0


@dataclass
class VTOLVehicleConfig:
    """
    Complete VTOL/Flying Car vehicle configuration
    Includes aerodynamics, propulsion, energy, and control
    """
    # Identification
    name: str
    manufacturer: str = ""
    category: str = "eVTOL"  # eVTOL, tiltrotor, ducted_fan, vectored_thrust
    
    # Mass properties
    max_takeoff_mass: float = 1500.0  # kg
    empty_mass: float = 1000.0  # kg
    payload_mass: float = 200.0  # kg
    battery_mass: float = 300.0  # kg
    
    # Center of gravity
    cg_x: float = 0.0  # meters from reference
    cg_y: float = 0.0
    cg_z: float = 0.0
    
    # Moments of inertia (kg·m²)
    ixx: float = 500.0
    iyy: float = 800.0
    izz: float = 1200.0
    
    # Aerodynamic reference
    reference_area: float = 10.0  # m²
    reference_span: float = 5.0  # m
    reference_chord: float = 2.0  # m
    
    # Body drag
    body_drag_coefficient: float = 0.15
    body_frontal_area: float = 2.0
    
    # Wing
    wing: WingSpec = field(default_factory=WingSpec)
    
    # Control surfaces
    control_surfaces: List[ControlSurfaceSpec] = field(default_factory=list)
    
    # Rotors/propulsors
    rotors: List[RotorSpec] = field(default_factory=list)
    
    # Motors (one per rotor typically)
    motors: List[MotorConfig] = field(default_factory=list)
    
    # Battery
    battery: BatteryConfig = field(default_factory=BatteryConfig)
    
    # Performance targets
    hover_ceiling: float = 3000.0  # m density altitude
    max_cruise_speed: float = 80.0  # m/s
    max_range: float = 100000.0  # m
    max_endurance: float = 3600.0  # s
    transition_speed: float = 30.0  # m/s
    max_climb_rate: float = 10.0  # m/s
    max_descent_rate: float = 5.0  # m/s
    
    # Noise
    noise_hover_sepl: float = 65.0  # dBA at 50m
    noise_cruise_sepl: float = 55.0  # dBA at 150m
    
    # Certification basis
    certification_category: str = "SC-VTOL"  # EASA SC-VTOL, FAA Part 23/21.17
    design_assurance_level: str = "DAL-A"
    
    # Derived properties
    @property
    def max_battery_energy(self) -> float:
        return self.battery.capacity_joules
    
    @property
    def disk_loading(self) -> float:
        """Average disk loading in hover (N/m²)"""
        total_disk_area = sum(r.disk_area * r.count for r in self.rotors)
        if total_disk_area == 0:
            return 0
        return self.max_takeoff_mass * STANDARD_GRAVITY / total_disk_area
    
    @property
    def power_loading(self) -> float:
        """Power loading in hover (W/N)"""
        total_power = sum(m.max_power for m in self.motors)
        total_thrust = self.max_takeoff_mass * STANDARD_GRAVITY
        if total_thrust == 0:
            return 0
        return total_power / total_thrust


# Predefined vehicle configurations matching aerodynamics module
def create_joby_s4_config() -> VTOLVehicleConfig:
    """Joby Aviation S4-style eVTOL configuration"""
    return VTOLVehicleConfig(
        name="Joby S4",
        manufacturer="Joby Aviation",
        category="tiltrotor",
        max_takeoff_mass=2177,
        empty_mass=1500,
        payload_mass=450,
        battery_mass=400,
        cg_x=0.0, cg_y=0.0, cg_z=0.2,
        ixx=1200, iyy=2000, izz=3000,
        reference_area=15.0, reference_span=12.0, reference_chord=1.25,
        body_drag_coefficient=0.06, body_frontal_area=1.8,
        wing=WingSpec(
            area=15.0, span=12.0, chord=1.25,
            aspect_ratio=9.6, sweep_deg=5, incidence_deg=1,
            airfoil="VR12"
        ),
        control_surfaces=[
            ControlSurfaceSpec("elevator", 3.0, 4.0, 0.75, 0.75, 25.0, 0.85, -5.0, 0, 0),
            ControlSurfaceSpec("rudder", 1.5, 1.2, 1.25, 0.75, 30.0, 0.7, -5.0, 0, 0.6)
        ],
        rotors=[
            RotorSpec(count=1, diameter=3.8, chord=0.25, blades=3, solidity=0.08,
                      max_rpm=4000, max_collective_deg=25, tilt_min_deg=0, tilt_max_deg=95,
                      position_x=1.0, position_y=-6.0, position_z=0.5, airfoil="VR12"),
            RotorSpec(count=1, diameter=3.8, chord=0.25, blades=3, solidity=0.08,
                      max_rpm=4000, max_collective_deg=25, tilt_min_deg=0, tilt_max_deg=95,
                      position_x=1.0, position_y=6.0, position_z=0.5, airfoil="VR12")
        ],
        motors=[
            MotorConfig(motor_type="axial_flux", max_power=400000, max_torque=800,
                        max_rpm=4000, efficiency=0.96, mass=35.0, kv_rating=50),
            MotorConfig(motor_type="axial_flux", max_power=400000, max_torque=800,
                        max_rpm=4000, efficiency=0.96, mass=35.0, kv_rating=50)
        ],
        battery=BatteryConfig(
            chemistry="Li-ion NMC 811", specific_energy=300, energy_density=750,
            max_charge_rate=3.0, max_discharge_rate=15.0,
            nominal_voltage=800, cell_count=192, mass=400
        ),
        hover_ceiling=3000,
        max_cruise_speed=90.0,
        max_range=240000,
        max_endurance=4500,
        transition_speed=50.0,
        max_climb_rate=12.0,
        max_descent_rate=6.0,
        noise_hover_sepl=65.0,
        noise_cruise_sepl=45.0,
        certification_category="SC-VTOL Enhanced"
    )


def create_lilium_jet_config() -> VTOLVehicleConfig:
    """Lilium Jet-style ducted fan configuration"""
    return VTOLVehicleConfig(
        name="Lilium Jet",
        manufacturer="Lilium",
        category="ducted_fan",
        max_takeoff_mass=1400,
        empty_mass=900,
        payload_mass=300,
        battery_mass=200,
        cg_x=0.5, cg_y=0.0, cg_z=0.1,
        ixx=600, iyy=800, izz=1200,
        reference_area=8.0, reference_span=8.0, reference_chord=1.0,
        body_drag_coefficient=0.10, body_frontal_area=1.2,
        wing=WingSpec(
            area=8.0, span=8.0, chord=1.0,
            aspect_ratio=8.0, sweep_deg=15, incidence_deg=3,
            airfoil="VR12", has_flaps=True, flap_area_ratio=0.25, max_flap_deg=45
        ),
        control_surfaces=[
            ControlSurfaceSpec("flaps", 2.0, 6.0, 0.33, 0.7, 45.0, 1.2, 0.3, 0, -0.1)
        ],
        rotors=[
            *[RotorSpec(count=1, diameter=0.6, chord=0.05, blades=7, solidity=0.15,
                       max_rpm=10000, max_collective_deg=20, tilt_min_deg=-10, tilt_max_deg=100,
                       position_x=0.5 + (i % 3) * 0.8, position_y=-3.5 + (i // 3) * 1.0,
                       position_z=0.2, airfoil="NACA_0012") for i in range(6)],
            *[RotorSpec(count=1, diameter=0.6, chord=0.05, blades=7, solidity=0.15,
                       max_rpm=10000, max_collective_deg=20, tilt_min_deg=-10, tilt_max_deg=100,
                       position_x=0.5 + (i % 3) * 0.8, position_y=3.5 - (i // 3) * 1.0,
                       position_z=0.2, airfoil="NACA_0012") for i in range(6)]
        ],
        motors=[MotorConfig(motor_type="PMSM", max_power=80000, max_torque=80,
                            max_rpm=10000, efficiency=0.94, mass=8.0, kv_rating=200) for _ in range(12)],
        battery=BatteryConfig(
            chemistry="Li-S", specific_energy=500, energy_density=1000,
            max_charge_rate=1.0, max_discharge_rate=5.0,
            nominal_voltage=800, cell_count=192, mass=200
        ),
        hover_ceiling=3000,
        max_cruise_speed=120.0,
        max_range=250000,
        max_endurance=5000,
        transition_speed=45.0,
        max_climb_rate=15.0,
        max_descent_rate=8.0,
        noise_hover_sepl=60.0,
        noise_cruise_sepl=50.0,
        certification_category="SC-VTOL"
    )


def create_archer_midnight_config() -> VTOLVehicleConfig:
    """Archer Midnight-style eVTOL (12 tilt-rotors)"""
    return VTOLVehicleConfig(
        name="Archer Midnight",
        manufacturer="Archer Aviation",
        category="tiltrotor",
        max_takeoff_mass=3175,
        empty_mass=2200,
        payload_mass=500,
        battery_mass=475,
        cg_x=0.0, cg_y=0.0, cg_z=0.2,
        ixx=2000, iyy=3500, izz=5000,
        reference_area=18.0, reference_span=14.0, reference_chord=1.29,
        body_drag_coefficient=0.08, body_frontal_area=2.2,
        wing=WingSpec(
            area=18.0, span=14.0, chord=1.29,
            aspect_ratio=10.9, sweep_deg=3, incidence_deg=2,
            airfoil="VR12"
        ),
        control_surfaces=[
            ControlSurfaceSpec("elevator", 4.0, 5.0, 0.8, 0.75, 25.0, 0.85, -6.0, 0, 0),
            ControlSurfaceSpec("rudder", 2.0, 1.5, 1.33, 0.75, 30.0, 0.7, -6.0, 0, 0.7)
        ],
        rotors=[
            *[RotorSpec(count=1, diameter=1.8, chord=0.2, blades=3, solidity=0.1,
                       max_rpm=4500, max_collective_deg=22, tilt_min_deg=0, tilt_max_deg=95,
                       position_x=1.5 + (i % 6) * 0.5 - 1.25, position_y=-7.0 + (i // 6) * 14.0,
                       position_z=0.5, airfoil="VR12") for i in range(12)]
        ],
        motors=[MotorConfig(motor_type="axial_flux", max_power=300000, max_torque=600,
                            max_rpm=4500, efficiency=0.96, mass=30.0, kv_rating=80) for _ in range(12)],
        battery=BatteryConfig(
            chemistry="Li-ion", specific_energy=280, energy_density=700,
            max_charge_rate=2.0, max_discharge_rate=12.0,
            nominal_voltage=800, cell_count=192, mass=475
        ),
        hover_ceiling=3000,
        max_cruise_speed=85.0,
        max_range=160000,
        max_endurance=4000,
        transition_speed=45.0,
        max_climb_rate=10.0,
        max_descent_rate=5.0,
        noise_hover_sepl=65.0,
        noise_cruise_sepl=55.0,
        certification_category="SC-VTOL"
    )


def create_volocity_config() -> VTOLVehicleConfig:
    """Volocopter VoloCity-style multirotor eVTOL"""
    return VTOLVehicleConfig(
        name="Volocopter VoloCity",
        manufacturer="Volocopter",
        category="multirotor",
        max_takeoff_mass=800,
        empty_mass=550,
        payload_mass=200,
        battery_mass=50,
        cg_x=0.0, cg_y=0.0, cg_z=0.3,
        ixx=300, iyy=300, izz=500,
        reference_area=2.0, reference_span=10.0, reference_chord=0.2,
        body_drag_coefficient=0.40, body_frontal_area=1.5,
        wing=WingSpec(area=0, span=0, chord=0, aspect_ratio=0),  # No wing
        control_surfaces=[],
        rotors=[
            *[RotorSpec(count=1, diameter=1.8, chord=0.15, blades=2, solidity=0.07,
                       max_rpm=1500, max_collective_deg=15, tilt_min_deg=0, tilt_max_deg=0,
                       position_x=1.5 * math.cos(i * math.pi / 9),
                       position_y=1.5 * math.sin(i * math.pi / 9),
                       position_z=0.5, airfoil="NACA_0012") for i in range(18)]
        ],
        motors=[MotorConfig(motor_type="PMSM", max_power=50000, max_torque=300,
                            max_rpm=1500, efficiency=0.93, mass=5.0, kv_rating=200) for _ in range(18)],
        battery=BatteryConfig(
            chemistry="Li-ion", specific_energy=250, energy_density=650,
            max_charge_rate=1.0, max_discharge_rate=5.0,
            nominal_voltage=400, cell_count=96, mass=50
        ),
        hover_ceiling=2000,
        max_cruise_speed=30.0,
        max_range=35000,
        max_endurance=1800,
        transition_speed=0.0,  # No transition
        max_climb_rate=4.0,
        max_descent_rate=3.0,
        noise_hover_sepl=65.0,
        noise_cruise_sepl=65.0,
        certification_category="SC-VTOL Light"
    )


def create_alef_model_a_config() -> VTOLVehicleConfig:
    """Alef Aeronautics Model A - flying car (roadable)"""
    return VTOLVehicleConfig(
        name="Alef Model A",
        manufacturer="Alef Aeronautics",
        category="roadable_flying_car",
        max_takeoff_mass=1200,
        empty_mass=850,
        payload_mass=200,
        battery_mass=150,
        cg_x=0.0, cg_y=0.0, cg_z=0.4,
        ixx=500, iyy=600, izz=1000,
        reference_area=3.0, reference_span=5.0, reference_chord=0.6,
        body_drag_coefficient=0.30, body_frontal_area=2.5,  # Car-like body
        wing=WingSpec(
            area=3.0, span=5.0, chord=0.6,
            aspect_ratio=8.3, sweep_deg=0, incidence_deg=0,
            airfoil="CLARK_Y", has_flaps=True, flap_area_ratio=0.3, max_flap_deg=40
        ),
        control_surfaces=[
            ControlSurfaceSpec("elevons", 0.6, 2.5, 0.24, 0.7, 25.0, 0.8, 1.5, -1.5, -0.2),
            ControlSurfaceSpec("elevons", 0.6, 2.5, 0.24, 0.7, 25.0, 0.8, 1.5, 1.5, -0.2)
        ],
        rotors=[
            *[RotorSpec(count=1, diameter=0.5, chord=0.08, blades=4, solidity=0.12,
                       max_rpm=8000, max_collective_deg=18, tilt_min_deg=0, tilt_max_deg=90,
                       position_x=0.5, position_y=-2.0 + i * 1.0, position_z=0.3,
                       airfoil="NACA_0012") for i in range(4)],
            *[RotorSpec(count=1, diameter=0.5, chord=0.08, blades=4, solidity=0.12,
                       max_rpm=8000, max_collective_deg=18, tilt_min_deg=0, tilt_max_deg=90,
                       position_x=-0.5, position_y=-2.0 + i * 1.0, position_z=0.3,
                       airfoil="NACA_0012") for i in range(4)]
        ],
        motors=[MotorConfig(motor_type="PMSM", max_power=80000, max_torque=100,
                            max_rpm=8000, efficiency=0.94, mass=4.0, kv_rating=300) for _ in range(8)],
        battery=BatteryConfig(
            chemistry="solid-state", specific_energy=400, energy_density=1000,
            max_charge_rate=4.0, max_discharge_rate=20.0,
            nominal_voltage=800, cell_count=192, mass=150
        ),
        hover_ceiling=3000,
        max_cruise_speed=60.0,
        max_range=180000,
        max_endurance=3600,
        transition_speed=30.0,
        max_climb_rate=10.0,
        max_descent_rate=5.0,
        noise_hover_sepl=70.0,
        noise_cruise_sepl=60.0,
        certification_category="SC-VTOL / Road Vehicle Dual Cert"
    )


def create_generic_evtol_config() -> VTOLVehicleConfig:
    """Generic 4-passenger eVTOL for simulation baseline"""
    return VTOLVehicleConfig(
        name="Generic eVTOL",
        manufacturer="Aerospace Simulation Foundation",
        category="eVTOL",
        max_takeoff_mass=1500,
        empty_mass=1000,
        payload_mass=300,
        battery_mass=200,
        cg_x=0.0, cg_y=0.0, cg_z=0.2,
        ixx=500, iyy=800, izz=1200,
        reference_area=12.0, reference_span=10.0, reference_chord=1.2,
        body_drag_coefficient=0.08, body_frontal_area=1.5,
        wing=WingSpec(
            area=12.0, span=10.0, chord=1.2,
            aspect_ratio=8.3, sweep_deg=5, incidence_deg=2,
            airfoil="VR12"
        ),
        control_surfaces=[
            ControlSurfaceSpec("elevator", 2.0, 3.0, 0.67, 0.75, 25.0, 0.85, -4.0, 0, 0),
            ControlSurfaceSpec("rudder", 1.5, 1.2, 1.25, 0.75, 30.0, 0.7, -4.0, 0, 0.6)
        ],
        rotors=[
            RotorSpec(count=1, diameter=1.2, chord=0.16, blades=3, solidity=0.1,
                      max_rpm=5000, max_collective_deg=20, tilt_min_deg=0, tilt_max_deg=0,
                      position_x=2.5, position_y=-3.0, position_z=0.2),
            RotorSpec(count=1, diameter=1.2, chord=0.16, blades=3, solidity=0.1,
                      max_rpm=5000, max_collective_deg=20, tilt_min_deg=0, tilt_max_deg=0,
                      position_x=2.5, position_y=3.0, position_z=0.2),
            RotorSpec(count=1, diameter=1.2, chord=0.16, blades=3, solidity=0.1,
                      max_rpm=5000, max_collective_deg=20, tilt_min_deg=0, tilt_max_deg=0,
                      position_x=-2.5, position_y=-3.0, position_z=0.2),
            RotorSpec(count=1, diameter=1.2, chord=0.16, blades=3, solidity=0.1,
                      max_rpm=5000, max_collective_deg=20, tilt_min_deg=0, tilt_max_deg=0,
                      position_x=-2.5, position_y=3.0, position_z=0.2),
            RotorSpec(count=1, diameter=1.6, chord=0.2, blades=5, solidity=0.12,
                      max_rpm=3000, max_collective_deg=25, tilt_min_deg=0, tilt_max_deg=0,
                      position_x=-4.5, position_y=0.0, position_z=0.3)
        ],
        motors=[
            MotorConfig(max_power=250000, max_torque=500, max_rpm=5000, mass=25.0) for _ in range(4)
        ] + [
            MotorConfig(max_power=300000, max_torque=800, max_rpm=3000, mass=35.0)
        ],
        battery=BatteryConfig(
            chemistry="Li-ion", specific_energy=250, energy_density=650,
            max_charge_rate=2.0, max_discharge_rate=10.0,
            nominal_voltage=800, cell_count=192, mass=200
        ),
        hover_ceiling=3000,
        max_cruise_speed=75.0,
        max_range=150000,
        max_endurance=3600,
        transition_speed=35.0,
        max_climb_rate=10.0,
        max_descent_rate=5.0,
        noise_hover_sepl=65.0,
        noise_cruise_sepl=55.0
    )


# Export all configs
VTOL_CONFIGS = {
    'joby_s4': create_joby_s4_config,
    'lilium_jet': create_lilium_jet_config,
    'archer_midnight': create_archer_midnight_config,
    'volocity': create_volocity_config,
    'alef_model_a': create_alef_model_a_config,
    'generic_evtol': create_generic_evtol_config
}

def get_vtol_config(name: str) -> VTOLVehicleConfig:
    """Get VTOL configuration by name"""
    if name in VTOL_CONFIGS:
        return VTOL_CONFIGS[name]()
    raise ValueError(f"Unknown VTOL config: {name}. Available: {list(VTOL_CONFIGS.keys())}")

def list_vtol_configs() -> List[str]:
    """List available VTOL configurations"""
    return list(VTOL_CONFIGS.keys())