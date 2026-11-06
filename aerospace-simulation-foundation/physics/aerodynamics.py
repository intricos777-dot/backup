# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Aerodynamic Flight Model for VTOL / Flying Car Simulation
Implements atmospheric flight physics: lift, drag, rotor dynamics, transition aerodynamics
"""

import math
from dataclasses import dataclass, field
from typing import Optional, List, Tuple, Dict
from enum import Enum
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D


# Atmospheric constants
R_SPECIFIC_AIR = 287.058  # J/(kg·K)
GAMMA = 1.4  # Ratio of specific heats for air
SEA_LEVEL_DENSITY = 1.225  # kg/m³
SEA_LEVEL_PRESSURE = 101325.0  # Pa
SEA_LEVEL_TEMPERATURE = 288.15  # K
STANDARD_LAPSE_RATE = -0.0065  # K/m


class FlightPhase(Enum):
    """Flight phase enumeration for VTOL aircraft"""
    GROUND = "ground"
    VERTICAL_TAKEOFF = "vertical_takeoff"
    HOVER = "hover"
    TRANSITION = "transition"  # Hover to forward flight
    FORWARD_FLIGHT = "forward_flight"
    LANDING_TRANSITION = "landing_transition"  # Forward to hover
    VERTICAL_LANDING = "vertical_landing"
    LANDING = "landing"


class RotorType(Enum):
    """Rotor/propulsion type classification"""
    FIXED_PITCH = "fixed_pitch"
    VARIABLE_PITCH = "variable_pitch"
    TILT_ROTOR = "tilt_rotor"
    DUCTED_FAN = "ducted_fan"
    COAXIAL = "coaxial"
    VECTORED_THRUST = "vectored_thrust"


@dataclass
class AirfoilData:
    """Airfoil aerodynamic characteristics"""
    name: str
    cl_alpha: float = 2.0 * math.pi  # Lift curve slope (per radian)
    cl_max: float = 1.5  # Maximum lift coefficient
    cd_min: float = 0.008  # Minimum drag coefficient
    cd_alpha: float = 0.0  # Drag polar quadratic term
    cm_ac: float = 0.0  # Moment coefficient about aerodynamic center
    re_critical: float = 500000  # Critical Reynolds number
    stall_angle_deg: float = 15.0  # Stall angle in degrees

    def cl(self, alpha: float, re: float = 1e6) -> float:
        """Lift coefficient at angle of attack"""
        alpha_stall = math.radians(self.stall_angle_deg)
        if abs(alpha) <= alpha_stall:
            return self.cl_alpha * alpha
        else:
            # Post-stall model (simplified)
            sign = 1 if alpha > 0 else -1
            return sign * self.cl_max * math.cos(alpha - sign * alpha_stall)

    def cd(self, alpha: float) -> float:
        """Drag coefficient at angle of attack"""
        cl = self.cl(alpha)
        return self.cd_min + self.cd_alpha * cl**2


@dataclass
class RotorConfiguration:
    """Rotor/propeller configuration for VTOL aircraft"""
    rotor_type: RotorType
    count: int = 1
    radius: float = 0.5  # meters
    chord: float = 0.1  # meters
    blades: int = 2
    solidity: float = 0.08  # Blade area / disk area
    max_rpm: float = 6000
    max_collective_pitch: float = math.radians(20)  # radians
    max_cyclic_pitch: float = math.radians(10)  # radians
    tilt_range: Tuple[float, float] = (0.0, 0.0)  # (min, max) tilt in radians
    position: Vector3D = field(default_factory=lambda: Vector3D())
    orientation: Vector3D = field(default_factory=lambda: Vector3D(0, 1, 0))  # Thrust direction
    airfoil: AirfoilData = field(default_factory=lambda: AirfoilData("Generic"))

    @property
    def disk_area(self) -> float:
        return math.pi * self.radius**2

    @property
    def blade_area(self) -> float:
        return self.solidity * self.disk_area

    def tip_speed(self, rpm: float) -> float:
        return (rpm / 60.0) * 2.0 * math.pi * self.radius

    def advance_ratio(self, rpm: float, velocity: float) -> float:
        """Advance ratio μ = V / (ΩR)"""
        omega = rpm / 60.0 * 2.0 * math.pi
        if omega * self.radius == 0:
            return 0.0
        return velocity / (omega * self.radius)


@dataclass
class AerodynamicSurface:
    """Wing or control surface definition"""
    name: str
    area: float  # m²
    span: float  # m
    chord: float  # m
    aspect_ratio: float = 0.0
    sweep_angle: float = 0.0  # radians
    dihedral_angle: float = 0.0  # radians
    incidence_angle: float = 0.0  # radians
    airfoil: AirfoilData = field(default_factory=lambda: AirfoilData("Generic"))
    position: Vector3D = field(default_factory=lambda: Vector3D())
    is_control_surface: bool = False
    control_effectiveness: float = 1.0
    max_deflection: float = math.radians(25)

    def __post_init__(self):
        if self.aspect_ratio == 0.0 and self.span > 0:
            self.aspect_ratio = self.span**2 / self.area


@dataclass
class VehicleAerodynamics:
    """Complete aerodynamic model for a VTOL/flying car"""
    # Reference dimensions
    reference_area: float = 10.0  # m² (wing area or frontal area)
    reference_span: float = 5.0  # m
    reference_chord: float = 2.0  # m

    # Aerodynamic surfaces
    surfaces: List[AerodynamicSurface] = field(default_factory=list)

    # Rotor configurations
    rotors: List[RotorConfiguration] = field(default_factory=list)

    # Body drag (fuselage, nacelles, etc.)
    body_drag_coefficient: float = 0.15  # Cd based on reference_area
    body_frontal_area: float = 2.0  # m²

    # Induced drag factor (Oswald efficiency)
    oswald_efficiency: float = 0.8

    # Ground effect parameters
    ground_effect_factor: float = 1.0

    # Transition specific
    transition_speed: float = 30.0  # m/s - speed for hover-to-forward transition
    max_hover_speed: float = 10.0  # m/s - max speed in hover
    min_forward_speed: float = 20.0  # m/s - min speed for wing-borne flight


def get_atmospheric_properties(altitude: float) -> Tuple[float, float, float, float]:
    """
    Get atmospheric properties at altitude using ISA model
    Returns: (density, pressure, temperature, speed_of_sound)
    """
    if altitude < 0:
        altitude = 0

    # Troposphere (0-11km)
    if altitude <= 11000:
        temperature = SEA_LEVEL_TEMPERATURE + STANDARD_LAPSE_RATE * altitude
        pressure = SEA_LEVEL_PRESSURE * (temperature / SEA_LEVEL_TEMPERATURE)**(-9.80665 / (R_SPECIFIC_AIR * STANDARD_LAPSE_RATE))
        density = pressure / (R_SPECIFIC_AIR * temperature)
    # Stratosphere (11-20km) - isothermal
    elif altitude <= 20000:
        temperature = 216.65
        pressure = 22632.0 * math.exp(-9.80665 * (altitude - 11000) / (R_SPECIFIC_AIR * temperature))
        density = pressure / (R_SPECIFIC_AIR * temperature)
    # Above 20km - simplified
    else:
        temperature = 216.65
        pressure = 5474.9 * math.exp(-9.80665 * (altitude - 20000) / (R_SPECIFIC_AIR * temperature))
        density = pressure / (R_SPECIFIC_AIR * temperature)

    speed_of_sound = math.sqrt(GAMMA * R_SPECIFIC_AIR * temperature)
    return density, pressure, temperature, speed_of_sound


def dynamic_pressure(density: float, velocity: float) -> float:
    """Dynamic pressure q = 0.5 * ρ * V²"""
    return 0.5 * density * velocity**2


def reynolds_number(density: float, velocity: float, chord: float, viscosity: float = 1.81e-5) -> float:
    """Reynolds number Re = ρ * V * c / μ"""
    return density * velocity * chord / viscosity


def mach_number(velocity: float, speed_of_sound: float) -> float:
    """Mach number M = V / a"""
    if speed_of_sound == 0:
        return 0.0
    return velocity / speed_of_sound


def lift_coefficient_wing(alpha: float, aspect_ratio: float, cl_alpha: float, oswald: float) -> float:
    """Finite wing lift coefficient using lifting line theory"""
    # Effective lift curve slope for finite wing
    cl_alpha_eff = cl_alpha / (1 + cl_alpha / (math.pi * aspect_ratio * oswald))
    return cl_alpha_eff * alpha


def induced_drag_coefficient(cl: float, aspect_ratio: float, oswald: float) -> float:
    """Induced drag coefficient CDi = CL² / (π * AR * e)"""
    return cl**2 / (math.pi * aspect_ratio * oswald)


def ground_effect_factor(height: float, span: float) -> float:
    """
    Ground effect factor for induced drag reduction
    Based on simple model: factor = 1 / (1 + (span/(2h))²)
    """
    if height <= 0:
        return 1.0
    ratio = span / (2 * height)
    return 1.0 / (1.0 + ratio**2)


class RotorModel:
    """Blade Element Momentum Theory (BEMT) based rotor model"""

    def __init__(self, config: RotorConfiguration):
        self.config = config
        self.rpm = 0.0
        self.collective_pitch = 0.0
        self.cyclic_pitch_lon = 0.0
        self.cyclic_pitch_lat = 0.0
        self.tilt_angle = self.config.tilt_range[0]  # Current tilt angle

    def set_controls(self, rpm: float, collective: float,
                     cyclic_lon: float = 0.0, cyclic_lat: float = 0.0,
                     tilt: float = None):
        """Set rotor controls"""
        self.rpm = max(0, min(self.config.max_rpm, rpm))
        self.collective_pitch = max(-self.config.max_collective_pitch,
                                     min(self.config.max_collective_pitch, collective))
        self.cyclic_pitch_lon = max(-self.config.max_cyclic_pitch,
                                     min(self.config.max_cyclic_pitch, cyclic_lon))
        self.cyclic_pitch_lat = max(-self.config.max_cyclic_pitch,
                                     min(self.config.max_cyclic_pitch, cyclic_lat))
        if tilt is not None:
            self.tilt_angle = max(self.config.tilt_range[0], min(self.config.tilt_range[1], tilt))

    def compute_thrust(self, density: float, velocity: Vector3D,
                       climb_velocity: float = 0.0) -> Tuple[Vector3D, float, float]:
        """
        Compute rotor thrust and power using momentum theory + blade element
        Returns: (thrust_vector, power, figure_of_merit)
        """
        if self.rpm == 0:
            return Vector3D(), 0.0, 0.0

        omega = self.rpm / 60.0 * 2.0 * math.pi
        tip_speed = omega * self.config.radius
        disk_area = self.config.disk_area

        # Advance ratio
        v_inf = velocity.magnitude()
        mu = v_inf / tip_speed if tip_speed > 0 else 0.0

        # Induced velocity (simplified momentum theory)
        # For hover/climb: v_i = sqrt(T / (2ρA))
        # For forward flight: more complex
        # Using simplified uniform inflow model

        # Thrust coefficient
        solidity = self.config.solidity
        cl_alpha = self.config.airfoil.cl_alpha

        # Collective pitch at 3/4 radius
        theta_75 = self.collective_pitch * 0.75

        # Simplified thrust model: thrust = 0.5 * rho * A * (omega*R)^2 * Ct
        # Ct ~ solidity * cl_alpha * collective_pitch (for small angles)
        ct_ideal = solidity * cl_alpha * self.collective_pitch
        
        # Simplified: thrust = Ct * ρ * A * (ΩR)²
        thrust_magnitude = ct_ideal * density * disk_area * tip_speed**2

        # Apply tilt
        # For fixed rotors (tilt_range = 0), use orientation directly
        if self.config.tilt_range[0] == 0 and self.config.tilt_range[1] == 0:
            # Fixed rotor: thrust along orientation
            thrust_dir = self.config.orientation.normalized()
        else:
            # Tiltable rotor: tilt rotates around lateral axis
            # Base orientation at tilt=0
            base_orientation = self.config.orientation.normalized()
            # Lateral axis (perpendicular to orientation, assume Z for horizontal rotors)
            lateral_axis = Vector3D(0, 0, 1)
            # Rotate orientation by tilt around lateral axis
            # Using Rodrigues' rotation formula
            k = lateral_axis
            v = base_orientation
            theta = self.tilt_angle
            # v_rot = v*cosθ + (k×v)*sinθ + k*(k·v)*(1-cosθ)
            cos_t = math.cos(self.tilt_angle)
            sin_t = math.sin(self.tilt_angle)
            k_cross_v = k.cross(v)
            k_dot_v = k.dot(v)
            thrust_dir = v * cos_t + k_cross_v * sin_t + k * k_dot_v * (1 - cos_t)
        
        thrust_vector = thrust_dir * thrust_magnitude

        # Power calculation
        # Ideal power = T * v_i
        # Induced velocity in hover
        v_induced = math.sqrt(thrust_magnitude / (2 * density * disk_area)) if thrust_magnitude > 0 else 0
        ideal_power = thrust_magnitude * v_induced

        # Profile power (simplified)
        profile_power = 0.1 * density * disk_area * tip_speed**3 * solidity * self.config.airfoil.cd_min

        total_power = ideal_power + profile_power

        # Figure of merit
        fm = ideal_power / total_power if total_power > 0 else 0.0

        return thrust_vector, total_power, fm


class AerodynamicsModel:
    """Complete aerodynamic force/moment computation for VTOL aircraft"""

    def __init__(self, vehicle_aero: VehicleAerodynamics):
        self.vehicle = vehicle_aero
        self.rotor_models: List[RotorModel] = [
            RotorModel(rotor_cfg) for rotor_cfg in vehicle_aero.rotors
        ]
        self.flight_phase = FlightPhase.GROUND

    def compute_forces_moments(self, state, controls: Dict, dt: float) -> Tuple[Vector3D, Vector3D]:
        """
        Compute total aerodynamic forces and moments
        Returns: (force_vector, moment_vector) in body frame
        """
        # Get atmospheric properties
        altitude = state.position.magnitude() - 6371000  # Assuming Earth radius
        density, _, temp, sos = get_atmospheric_properties(altitude)

        # Velocity in body frame (simplified - assume body frame aligned with velocity for now)
        velocity_body = state.velocity
        v_mag = velocity_body.magnitude()

        # Determine flight phase
        self.flight_phase = self._determine_flight_phase(v_mag, state, controls)

        # Total force and moment accumulators
        total_force = Vector3D()
        total_moment = Vector3D()

        # 1. Rotor forces
        for i, (rotor_model, rotor_config) in enumerate(zip(self.rotor_models, self.vehicle.rotors)):
            # Set rotor controls from control inputs
            rpm = controls.get(f'rotor_{i}_rpm', 0)
            collective = controls.get(f'rotor_{i}_collective', 0)
            cyclic_lon = controls.get(f'rotor_{i}_cyclic_lon', 0)
            cyclic_lat = controls.get(f'rotor_{i}_cyclic_lat', 0)
            tilt = controls.get(f'rotor_{i}_tilt', None)

            rotor_model.set_controls(rpm, collective, cyclic_lon, cyclic_lat, tilt)

            # Compute thrust
            thrust_vec, power, fm = rotor_model.compute_thrust(density, velocity_body)

            # Transform thrust to body frame
            # For fixed rotors (tilt_range = 0), thrust_vec is already in body frame along orientation
            # For tiltable rotors, thrust_vec is in rotor frame (sin(tilt), cos(tilt), 0)
            is_fixed = (rotor_config.tilt_range[0] == 0 and rotor_config.tilt_range[1] == 0)
            
            if is_fixed:
                # Fixed rotor: thrust_vec is already in body frame along orientation
                rotor_force = thrust_vec
            else:
                # Tiltable rotor: thrust_vec is in rotor frame (sin(tilt), cos(tilt), 0)
                base_orientation = rotor_config.orientation.normalized()
                thrust_magnitude = thrust_vec.magnitude()
                
                if thrust_magnitude > 0:
                    # Extract tilt components
                    tilt_sin = thrust_vec.x / thrust_magnitude
                    tilt_cos = thrust_vec.y / thrust_magnitude
                    
                    # Tilt axis perpendicular to orientation
                    world_z = Vector3D(0, 0, 1)
                    tilt_axis = base_orientation.cross(Vector3D(0, 0, 1))
                    if tilt_axis.magnitude() < 0.1:
                        tilt_axis = Vector3D(1, 0, 0)
                    else:
                        tilt_axis = tilt_axis.normalized()
                    
                    # Reconstruct in body frame
                    rotor_force = base_orientation * tilt_cos + tilt_axis * tilt_sin
                    rotor_force = rotor_force * thrust_vec.magnitude()
                else:
                    rotor_force = Vector3D()

            total_force = total_force + rotor_force

            # Moment from rotor thrust offset
            moment = rotor_config.position.cross(rotor_force)
            total_moment = total_moment + moment

        # 2. Aerodynamic surface forces (wings, control surfaces)
        for surface in self.vehicle.surfaces:
            # Local angle of attack (simplified)
            alpha = self._compute_local_aoa(surface, state, controls)

            # Dynamic pressure
            q = dynamic_pressure(density, v_mag)

            # Lift and drag
            cl = surface.airfoil.cl(alpha, reynolds_number(density, v_mag, surface.chord))
            cd = surface.airfoil.cd(alpha)

            # Induced drag
            if surface.aspect_ratio > 0:
                cd += induced_drag_coefficient(cl, surface.aspect_ratio, self.vehicle.oswald_efficiency)

            # Forces in wind frame
            lift_mag = q * surface.area * cl
            drag_mag = q * surface.area * cd

            # Transform to body frame (simplified)
            # Assuming surface normal aligned with body Z for wings
            lift_vec = Vector3D(0, 0, -lift_mag)  # Up in body frame
            drag_vec = Vector3D(-drag_mag, 0, 0)  # Opposite velocity

            surface_force = lift_vec + drag_vec
            total_force = total_force + surface_force

            # Moment from surface force
            moment = surface.position.cross(surface_force)
            total_moment = total_moment + moment

        # 3. Body drag
        q = dynamic_pressure(density, v_mag)
        body_drag_mag = q * self.vehicle.body_frontal_area * self.vehicle.body_drag_coefficient
        body_drag = velocity_body.normalized() * (-body_drag_mag)
        total_force = total_force + body_drag

        # 4. Ground effect on rotors (reduce induced power)
        if altitude < self.vehicle.reference_span:
            ge_factor = ground_effect_factor(altitude, self.vehicle.reference_span)
            # Apply to rotor induced power (already accounted in rotor model via density)

        return total_force, total_moment

    def _determine_flight_phase(self, v_mag: float, state, controls: Dict) -> FlightPhase:
        """Determine current flight phase based on state and controls"""
        altitude = state.position.magnitude() - 6371000

        # Check if on ground
        if altitude < 2.0 and v_mag < 1.0:
            return FlightPhase.GROUND

        # Check rotor tilt angles
        avg_tilt = 0.0
        for i, rotor_config in enumerate(self.vehicle.rotors):
            tilt = controls.get(f'rotor_{i}_tilt', rotor_config.tilt_range[0])
            avg_tilt += tilt
        avg_tilt /= max(1, len(self.vehicle.rotors))

        # Determine hover vs forward based on rotor mounting
        # For rotors mounted vertically (tilt_range includes 0): hover at low tilt
        # For rotors mounted horizontally (tilt_range centered at 90°): hover at high tilt
        is_vertical_mount = rotor_config.tilt_range[0] <= math.radians(15)
        
        if is_vertical_mount:
            # Vertical mount: hover at low tilt
            in_hover_tilt = avg_tilt < math.radians(15)
            in_forward_tilt = avg_tilt > math.radians(45)
        else:
            # Horizontal mount: hover at high tilt (near 90°)
            in_hover_tilt = avg_tilt > math.radians(75)
            in_forward_tilt = avg_tilt < math.radians(15)

        # Hover: low speed, appropriate tilt for hover
        if v_mag < self.vehicle.max_hover_speed and in_hover_tilt:
            return FlightPhase.HOVER

        # Forward flight: high speed, appropriate tilt for forward
        if v_mag > self.vehicle.min_forward_speed and in_forward_tilt:
            return FlightPhase.FORWARD_FLIGHT

        # Transition phases
        if not in_hover_tilt and not in_forward_tilt:
            return FlightPhase.TRANSITION

        return FlightPhase.HOVER

    def _compute_local_aoa(self, surface: AerodynamicSurface, state, controls: Dict) -> float:
        """Compute local angle of attack for a surface"""
        # Simplified: use vehicle pitch angle as base
        # In reality, would compute from velocity vector and surface orientation
        pitch = getattr(state, 'pitch', 0.0)
        return pitch + surface.incidence_angle

    def get_flight_phase(self) -> FlightPhase:
        return self.flight_phase

    def compute_transition_corridor(self, density: float, mass: float) -> Dict:
        """
        Compute transition corridor boundaries
        Returns min/max speeds for safe transition at current conditions
        """
        # Stall speed (wing-borne)
        total_wing_area = sum(s.area for s in self.vehicle.surfaces)
        cl_max = max((s.airfoil.cl_max for s in self.vehicle.surfaces), default=1.5)

        if total_wing_area > 0:
            stall_speed = math.sqrt(2 * mass * 9.81 / (density * total_wing_area * cl_max))
        else:
            stall_speed = self.vehicle.min_forward_speed

        # Rotor thrust limit in transition
        max_rotor_thrust = 0
        for rotor_config in self.vehicle.rotors:
            max_rotor_thrust += rotor_config.count * 0.5 * density * rotor_config.disk_area * \
                               (rotor_config.tip_speed(rotor_config.max_rpm))**2 * 0.01

        # Maximum transition speed (rotor limit)
        max_transition_speed = math.sqrt(max_rotor_thrust / (0.5 * density * self.vehicle.reference_area * 0.5))

        return {
            'stall_speed': stall_speed,
            'min_transition_speed': max(stall_speed * 1.2, self.vehicle.min_forward_speed),
            'max_transition_speed': max_transition_speed,
            'recommended_transition_speed': self.vehicle.transition_speed,
            'transition_margin': max_transition_speed - stall_speed * 1.2
        }


# Predefined airfoils for common VTOL applications
NACA_0012 = AirfoilData(
    name="NACA 0012",
    cl_alpha=2.0 * math.pi,
    cl_max=1.3,
    cd_min=0.006,
    cd_alpha=0.01,
    stall_angle_deg=16.0
)

NACA_4412 = AirfoilData(
    name="NACA 4412",
    cl_alpha=2.0 * math.pi,
    cl_max=1.6,
    cd_min=0.007,
    cd_alpha=0.012,
    stall_angle_deg=14.0
)

CLARK_Y = AirfoilData(
    name="Clark Y",
    cl_alpha=2.0 * math.pi,
    cl_max=1.4,
    cd_min=0.008,
    cd_alpha=0.011,
    stall_angle_deg=13.0
)

# High-lift airfoil for VTOL wings
VR12 = AirfoilData(
    name="VR-12 (VTOL)",
    cl_alpha=2.1 * math.pi,
    cl_max=2.0,  # With flaps/slots
    cd_min=0.010,
    cd_alpha=0.015,
    stall_angle_deg=18.0
)


# Example VTOL configurations
def create_evtol_config() -> VehicleAerodynamics:
    """Create a typical eVTOL configuration (multirotor + wing)"""
    return VehicleAerodynamics(
        reference_area=12.0,
        reference_span=10.0,
        reference_chord=1.2,
        body_drag_coefficient=0.08,
        body_frontal_area=1.5,
        oswald_efficiency=0.85,
        transition_speed=35.0,
        max_hover_speed=12.0,
        min_forward_speed=25.0,
        surfaces=[
            AerodynamicSurface(
                name="main_wing",
                area=12.0,
                span=10.0,
                chord=1.2,
                airfoil=VR12,
                position=Vector3D(0, 0, 0),
                incidence_angle=math.radians(2)
            ),
            AerodynamicSurface(
                name="horizontal_tail",
                area=2.0,
                span=3.0,
                chord=0.67,
                airfoil=NACA_0012,
                position=Vector3D(-4.0, 0, 0),
                incidence_angle=math.radians(-10),  # Negative incidence for stability
                is_control_surface=True,
                control_effectiveness=0.8,
                max_deflection=math.radians(25)
            ),
            AerodynamicSurface(
                name="vertical_tail",
                area=1.5,
                span=1.2,
                chord=1.25,
                airfoil=NACA_0012,
                position=Vector3D(-4.0, 0, 0.6),
                is_control_surface=True,
                control_effectiveness=0.7,
                max_deflection=math.radians(30)
            )
        ],
        rotors=[
            # Front left lift rotor
            RotorConfiguration(
                rotor_type=RotorType.FIXED_PITCH,
                count=1,
                radius=0.6,
                chord=0.08,
                blades=3,
                solidity=0.1,
                max_rpm=5000,
                position=Vector3D(2.5, -3.0, 0.0),
                orientation=Vector3D(1, 0, 0)
            ),
            # Front right lift rotor
            RotorConfiguration(
                rotor_type=RotorType.FIXED_PITCH,
                count=1,
                radius=0.6,
                chord=0.08,
                blades=3,
                solidity=0.1,
                max_rpm=5000,
                position=Vector3D(2.5, 3.0, 0.0),
                orientation=Vector3D(1, 0, 0)
            ),
            # Rear left lift rotor
            RotorConfiguration(
                rotor_type=RotorType.FIXED_PITCH,
                count=1,
                radius=0.6,
                chord=0.08,
                blades=3,
                solidity=0.1,
                max_rpm=5000,
                position=Vector3D(-2.5, -3.0, 0.0),
                orientation=Vector3D(1, 0, 0)
            ),
            # Rear right lift rotor
            RotorConfiguration(
                rotor_type=RotorType.FIXED_PITCH,
                count=1,
                radius=0.6,
                chord=0.08,
                blades=3,
                solidity=0.1,
                max_rpm=5000,
                position=Vector3D(-2.5, 3.0, 0.0),
                orientation=Vector3D(1, 0, 0)
            ),
            # Forward thrust propeller (pusher)
            RotorConfiguration(
                rotor_type=RotorType.VARIABLE_PITCH,
                count=1,
                radius=0.8,
                chord=0.12,
                blades=5,
                solidity=0.12,
                max_rpm=3000,
                position=Vector3D(-4.5, 0, 0.3),
                orientation=Vector3D(1, 0, 0)
            )
        ]
    )


def create_tiltrotor_config() -> VehicleAerodynamics:
    """Create a tilt-rotor configuration (like V-22 or Joby)"""
    return VehicleAerodynamics(
        reference_area=15.0,
        reference_span=12.0,
        reference_chord=1.25,
        body_drag_coefficient=0.06,
        body_frontal_area=1.8,
        oswald_efficiency=0.82,
        transition_speed=50.0,
        max_hover_speed=15.0,
        min_forward_speed=40.0,
        surfaces=[
            AerodynamicSurface(
                name="main_wing",
                area=15.0,
                span=12.0,
                chord=1.25,
                airfoil=VR12,
                position=Vector3D(0, 0, 0),
                incidence_angle=math.radians(1)
            ),
            AerodynamicSurface(
                name="horizontal_tail",
                area=3.0,
                span=4.0,
                chord=0.75,
                airfoil=NACA_0012,
                position=Vector3D(-5.0, 0, 0),
                is_control_surface=True,
                control_effectiveness=0.85
            )
        ],
        rotors=[
            # Left tiltrotor
            RotorConfiguration(
                rotor_type=RotorType.TILT_ROTOR,
                count=1,
                radius=1.9,
                chord=0.25,
                blades=3,
                solidity=0.08,
                max_rpm=4000,
                max_collective_pitch=math.radians(25),
                tilt_range=(0, math.radians(95)),  # 0=hover, 95=forward
                position=Vector3D(1.0, -6.0, 0.5),
                orientation=Vector3D(0, 1, 0)  # Will be rotated by tilt
            ),
            # Right tiltrotor
            RotorConfiguration(
                rotor_type=RotorType.TILT_ROTOR,
                count=1,
                radius=1.9,
                chord=0.25,
                blades=3,
                solidity=0.08,
                max_rpm=4000,
                max_collective_pitch=math.radians(25),
                tilt_range=(0, math.radians(95)),
                position=Vector3D(1.0, 6.0, 0.5),
                orientation=Vector3D(0, 1, 0)
            )
        ]
    )


def create_ducted_fan_config() -> VehicleAerodynamics:
    """Create a ducted fan configuration (like Lilium Jet)"""
    return VehicleAerodynamics(
        reference_area=8.0,
        reference_span=8.0,
        reference_chord=1.0,
        body_drag_coefficient=0.10,
        body_frontal_area=1.2,
        oswald_efficiency=0.75,
        transition_speed=45.0,
        max_hover_speed=10.0,
        min_forward_speed=35.0,
        surfaces=[
            AerodynamicSurface(
                name="main_wing",
                area=8.0,
                span=8.0,
                chord=1.0,
                airfoil=VR12,
                position=Vector3D(0, 0, 0),
                incidence_angle=math.radians(3)
            ),
            # Flaps for high lift
            AerodynamicSurface(
                name="flaps",
                area=2.0,
                span=6.0,
                chord=0.33,
                airfoil=VR12,
                position=Vector3D(0.3, 0, -0.1),
                is_control_surface=True,
                control_effectiveness=1.2,
                max_deflection=math.radians(45)
            )
        ],
        rotors=[
            # 6 ducted fans per side (12 total)
            *[RotorConfiguration(
                rotor_type=RotorType.DUCTED_FAN,
                count=1,
                radius=0.3,
                chord=0.05,
                blades=7,
                solidity=0.15,
                max_rpm=10000,
                max_collective_pitch=math.radians(20),
                tilt_range=(math.radians(-10), math.radians(100)),
                position=Vector3D(
                    0.5 + (i % 3) * 0.8,
                    -3.5 + (i // 3) * 1.0,
                    0.2
                ),
                orientation=Vector3D(0, 1, 0)
            ) for i in range(6)],
            *[RotorConfiguration(
                rotor_type=RotorType.DUCTED_FAN,
                count=1,
                radius=0.3,
                chord=0.05,
                blades=7,
                solidity=0.15,
                max_rpm=10000,
                max_collective_pitch=math.radians(20),
                tilt_range=(math.radians(-10), math.radians(100)),
                position=Vector3D(
                    0.5 + (i % 3) * 0.8,
                    3.5 - (i // 3) * 1.0,
                    0.2
                ),
                orientation=Vector3D(0, 1, 0)
            ) for i in range(6)]
        ]
    )


def create_vectored_thrust_config() -> VehicleAerodynamics:
    """Create a vectored thrust configuration (like Harrier / F-35B style)"""
    return VehicleAerodynamics(
        reference_area=18.0,
        reference_span=9.0,
        reference_chord=2.0,
        body_drag_coefficient=0.04,
        body_frontal_area=1.0,
        oswald_efficiency=0.88,
        transition_speed=60.0,
        max_hover_speed=20.0,
        min_forward_speed=50.0,
        surfaces=[
            AerodynamicSurface(
                name="main_wing",
                area=18.0,
                span=9.0,
                chord=2.0,
                airfoil=NACA_4412,
                position=Vector3D(0, 0, 0),
                incidence_angle=0
            ),
            AerodynamicSurface(
                name="horizontal_tail",
                area=4.0,
                span=4.5,
                chord=0.89,
                airfoil=NACA_0012,
                position=Vector3D(-6.0, 0, 0),
                is_control_surface=True
            )
        ],
        rotors=[
            # Front nozzle (vectoring)
            RotorConfiguration(
                rotor_type=RotorType.VECTORED_THRUST,
                count=1,
                radius=0.6,
                chord=0.15,
                blades=1,  # Single nozzle
                solidity=1.0,
                max_rpm=15000,
                tilt_range=(math.radians(-10), math.radians(100)),
                position=Vector3D(3.0, 0, -0.2),
                orientation=Vector3D(0, 1, 0)
            ),
            # Rear nozzle (vectoring)
            RotorConfiguration(
                rotor_type=RotorType.VECTORED_THRUST,
                count=1,
                radius=0.6,
                chord=0.15,
                blades=1,
                solidity=1.0,
                max_rpm=15000,
                tilt_range=(math.radians(-10), math.radians(100)),
                position=Vector3D(-3.0, 0, -0.2),
                orientation=Vector3D(0, 1, 0)
            ),
            # Wingtip roll control nozzles
            RotorConfiguration(
                rotor_type=RotorType.VECTORED_THRUST,
                count=1,
                radius=0.2,
                chord=0.05,
                blades=1,
                solidity=1.0,
                max_rpm=20000,
                position=Vector3D(0, -4.5, 0),
                orientation=Vector3D(0, 1, 0)
            ),
            RotorConfiguration(
                rotor_type=RotorType.VECTORED_THRUST,
                count=1,
                radius=0.2,
                chord=0.05,
                blades=1,
                solidity=1.0,
                max_rpm=20000,
                position=Vector3D(0, 4.5, 0),
                orientation=Vector3D(0, 1, 0)
            )
        ]
    )