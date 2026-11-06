# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Trajectory Simulation Engine
Implements physics-based flight path calculations with RK4 integration
Includes VTOL/flying car aerodynamic simulation
"""

import math
from typing import List, Tuple, Optional, Callable, Dict
from dataclasses import dataclass, field
from enum import Enum
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D
from physics import (
    GravitationalField, PropulsionSystem, PropulsionType,
    FlightPhase, RotorType, VehicleAerodynamics, AerodynamicsModel,
    get_atmospheric_properties, create_evtol_config, create_tiltrotor_config,
    create_ducted_fan_config, create_vectored_thrust_config
)
from core.config import (
    CelestialBody, RocketConfiguration, ExoticPropulsionConfig,
    SimulationParams, STANDARD_GRAVITY
)

@dataclass
class StateVector:
    """State of vehicle at a given time"""
    position: Vector3D
    velocity: Vector3D
    mass: float
    fuel: float
    time: float = 0.0
    
    def copy(self) -> 'StateVector':
        return StateVector(
            position=Vector3D(self.position.x, self.position.y, self.position.z),
            velocity=Vector3D(self.velocity.x, self.velocity.y, self.velocity.z),
            mass=self.mass,
            fuel=self.fuel,
            time=self.time
        )


@dataclass
class VTOLStateVector(StateVector):
    """Extended state vector for VTOL aircraft with orientation and rotor states"""
    # Orientation (Euler angles in radians)
    roll: float = 0.0
    pitch: float = 0.0
    yaw: float = 0.0
    
    # Angular velocity (rad/s)
    roll_rate: float = 0.0
    pitch_rate: float = 0.0
    yaw_rate: float = 0.0
    
    # Rotor states
    rotor_rpms: List[float] = field(default_factory=list)
    rotor_collectives: List[float] = field(default_factory=list)
    rotor_tilts: List[float] = field(default_factory=list)
    
    # Flight phase
    flight_phase: FlightPhase = FlightPhase.GROUND
    
    # Energy/battery
    battery_energy: float = 0.0  # Joules
    max_battery_energy: float = 0.0
    
    def copy(self) -> 'VTOLStateVector':
        base = super().copy()
        return VTOLStateVector(
            position=base.position,
            velocity=base.velocity,
            mass=base.mass,
            fuel=base.fuel,
            time=base.time,
            roll=self.roll,
            pitch=self.pitch,
            yaw=self.yaw,
            roll_rate=self.roll_rate,
            pitch_rate=self.pitch_rate,
            yaw_rate=self.yaw_rate,
            rotor_rpms=self.rotor_rpms.copy(),
            rotor_collectives=self.rotor_collectives.copy(),
            rotor_tilts=self.rotor_tilts.copy(),
            flight_phase=self.flight_phase,
            battery_energy=self.battery_energy,
            max_battery_energy=self.max_battery_energy
        )
    
    def to_body_frame(self, world_vector: Vector3D) -> Vector3D:
        """Transform world vector to body frame using current orientation"""
        # Rotation matrix from Euler angles (ZYX convention: yaw, pitch, roll)
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        cr, sr = math.cos(self.roll), math.sin(self.roll)
        
        # R = Rz(yaw) * Ry(pitch) * Rx(roll)
        # World to body is transpose
        x = world_vector.x * (cy * cp) + world_vector.y * (cy * sp * sr - sy * cr) + world_vector.z * (cy * sp * cr + sy * sr)
        y = world_vector.x * (sy * cp) + world_vector.y * (sy * sp * sr + cy * cr) + world_vector.z * (sy * sp * cr - cy * sr)
        z = world_vector.x * (-sp) + world_vector.y * (cp * sr) + world_vector.z * (cp * cr)
        
        return Vector3D(x, y, z)
    
    def to_world_frame(self, body_vector: Vector3D) -> Vector3D:
        """Transform body vector to world frame"""
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        cr, sr = math.cos(self.roll), math.sin(self.roll)
        
        # World = R * body
        x = body_vector.x * (cy * cp) + body_vector.y * (sy * cp) + body_vector.z * (-sp)
        y = body_vector.x * (cy * sp * sr - sy * cr) + body_vector.y * (sy * sp * sr + cy * cr) + body_vector.z * (cp * sr)
        z = body_vector.x * (cy * sp * cr + sy * sr) + body_vector.y * (sy * sp * cr - cy * sr) + body_vector.z * (cp * cr)
        
        return Vector3D(x, y, z)

class TrajectorySimulator:
    """
    Simulates rocket trajectories with full physics
    Uses 4th order Runge-Kutta integration for accuracy
    """
    
    def __init__(self, params: SimulationParams = None):
        self.params = params or SimulationParams()
        self.celestial_bodies: List[CelestialBody] = []
        self.propulsion_systems: List[PropulsionSystem] = []
        self.thrust_profile: Optional[Callable] = None
        
    def add_celestial_body(self, body: CelestialBody):
        self.celestial_bodies.append(body)
        
    def get_gravitational_acceleration(self, position: Vector3D) -> Vector3D:
        """Sum all gravitational influences at a position"""
        total_accel = Vector3D()
        
        for body in self.celestial_bodies:
            # Approximate body as point mass at origin
            body_field = GravitationalField(body.mass, Vector3D())
            
            # Adjust for body center if position is relative to body surface
            r = position.magnitude()
            if r > 0:
                accel = body_field.gravity_acceleration(position)
                total_accel = total_accel + accel
                
        return total_accel
    
    def get_atmospheric_density(self, altitude: float) -> float:
        """Get atmospheric density at given altitude above sea level"""
        if altitude < 0:
            return 0
            
        for layer in STANDARD_ATMOSPHERE:
            if layer.altitude_min <= altitude <= layer.altitude_max:
                return layer.density
        
        # Above 86km - exosphere approximation
        if altitude > 86000:
            return 5e-10 * math.exp(-(altitude - 86000) / 70000)
        
        return 0
    
    def compute_derivatives(self, state: StateVector, t: float) -> Tuple[Vector3D, Vector3D]:
        """
        Compute derivatives for state integration
        Returns (velocity, acceleration)
        """
        position = state.position
        velocity = state.velocity
        mass = state.mass
        
        # Gravitational acceleration
        accel = self.get_gravitational_acceleration(position)
        
        # Thrust acceleration (from active propulsion systems)
        if self.thrust_profile and t >= 0:
            thrust_vector = self.thrust_profile(t, state)
            if thrust_vector.magnitude() > 0 and mass > 0:
                accel = accel + thrust_vector * (1.0 / mass)
        
        return velocity, accel
    
    def rk4_step(self, state: StateVector, dt: float) -> StateVector:
        """
        Perform one RK4 integration step
        """
        t = state.time
        
        # k1
        v1, a1 = self.compute_derivatives(state, t)
        
        # k2
        state_k2 = StateVector(
            position = state.position + v1 * (dt/2),
            velocity = state.velocity + a1 * (dt/2),
            mass = state.mass,
            fuel = state.fuel,
            time = t + dt/2
        )
        v2, a2 = self.compute_derivatives(state_k2, t + dt/2)
        
        # k3
        state_k3 = StateVector(
            position = state.position + v2 * (dt/2),
            velocity = state.velocity + a2 * (dt/2),
            mass = state.mass,
            fuel = state.fuel,
            time = t + dt/2
        )
        v3, a3 = self.compute_derivatives(state_k3, t + dt/2)
        
        # k4
        state_k4 = StateVector(
            position = state.position + v3 * dt,
            velocity = state.velocity + a3 * dt,
            mass = state.mass,
            fuel = state.fuel,
            time = t + dt
        )
        v4, a4 = self.compute_derivatives(state_k4, t + dt)
        
        # Combine
        new_position = state.position + (v1 + v2*2 + v3*2 + v4) * (dt/6)
        new_velocity = state.velocity + (a1 + a2*2 + a3*2 + a4) * (dt/6)
        
        return StateVector(
            position=new_position,
            velocity=new_velocity,
            mass=state.mass,
            fuel=state.fuel,
            time=t + dt
        )
    
    def simulate(self, initial_state: StateVector, duration: float = None) -> List[StateVector]:
        """
        Run full trajectory simulation
        Returns list of states at each time step
        """
        if duration is None:
            duration = self.params.max_time
            
        dt = self.params.time_step
        num_steps = int(duration / dt)
        
        states = [initial_state.copy()]
        current_state = initial_state.copy()
        
        for _ in range(num_steps):
            current_state = self.rk4_step(current_state, dt)
            states.append(current_state.copy())
            
            # Check for termination conditions
            if self._check_termination(current_state):
                break
                
            # Update mass if burning fuel
            current_state = self._update_fuel_consumption(current_state, dt)
            
        return states
    
    def _check_termination(self, state: StateVector) -> bool:
        """Check if simulation should terminate"""
        # Below planetary surface
        if state.position.magnitude() < 1000:  # 1km from center
            return True
        
        # Maximum time exceeded
        if state.time >= self.params.max_time:
            return True
            
        # Vehicle destroyed
        if state.mass <= 0:
            return True
            
        return False
    
    def _update_fuel_consumption(self, state: StateVector, dt: float) -> StateVector:
        """Update fuel mass based on propulsion consumption"""
        if self.thrust_profile:
            # Simplified: assume constant ISP when thrusting
            isp = 300  # Default sea-level Isp
            g0 = 9.80665
            
            # Calculate thrust at this moment
            thrust_vec = self.thrust_profile(state.time, state)
            thrust_mag = thrust_vec.magnitude()
            
            if thrust_mag > 0:
                # Fuel flow rate = Thrust / (Isp * g0)
                fuel_flow = thrust_mag / (isp * g0)
                fuel_used = fuel_flow * dt
                
                new_fuel = max(0, state.fuel - fuel_used)
                new_mass = state.mass - fuel_used
                
                return StateVector(
                    position=state.position,
                    velocity=state.velocity,
                    mass=new_mass,
                    fuel=new_fuel,
                    time=state.time
                )
        
        return state

# Convenience functions for common scenarios
def launch_from_earth(
    payload_mass: float = 1000,
    initial_altitude: float = 0,
    simulation_time: float = 500
) -> List[StateVector]:
    """Simulate a simple launch from Earth's surface"""
    
    sim = TrajectorySimulator()
    earth = CelestialBody.earth()
    sim.add_celestial_body(earth)
    
    # Initial position at surface
    initial_pos = Vector3D(earth.radius + initial_altitude, 0, 0)
    initial_vel = Vector3D(0, 0, 0)
    
    # Rocket mass (approximate values)
    initial_mass = 50000  # kg
    fuel_mass = 40000     # kg
    
    initial_state = StateVector(
        position=initial_pos,
        velocity=initial_vel,
        mass=initial_mass,
        fuel=fuel_mass
    )
    
    # Simple thrust profile - full throttle for first 60s
    def thrust_profile(t, state):
        if t < 60:
            return Vector3D(0, 500000, 0)  # 500 kN upward thrust
        return Vector3D()
    
    sim.thrust_profile = thrust_profile
    
    return sim.simulate(initial_state, simulation_time)

def earth_to_moon_transfer(
    launch_velocity: float = 9000  # m/s at periapsis
) -> List[StateVector]:
    """Simulate Earth-Moon transfer trajectory"""
    
    sim = TrajectorySimulator()
    earth = CelestialBody.earth()
    moon = CelestialBody.moon()
    
    sim.add_celestial_body(earth)
    
    # Initial position at low Earth orbit
    initial_pos = Vector3D(earth.radius + 300000, 0, 0)  # ~300km orbit
    # Circular orbit velocity
    v_circular = math.sqrt(earth.mass * 6.67430e-11 / initial_pos.magnitude())
    initial_vel = Vector3D(0, v_circular + launch_velocity, 0)
    
    initial_state = StateVector(
        position=initial_pos,
        velocity=initial_vel,
        mass=5000,
        fuel=0
    )
    
    return sim.simulate(initial_state, 3600 * 24 * 3)  # 3 days


# ============================================================================
# VTOL / Flying Car Trajectory Simulator
# ============================================================================

class VTOLTrajectorySimulator:
    """
    VTOL/Flying Car trajectory simulator with full aerodynamic modeling
    Supports hover, transition, and forward flight phases
    """
    
    def __init__(self, 
                 vehicle_aero: VehicleAerodynamics = None,
                 params: SimulationParams = None):
        self.params = params or SimulationParams()
        self.celestial_bodies: List[CelestialBody] = []
        self.vehicle_aero = vehicle_aero or create_evtol_config()
        self.aero_model = AerodynamicsModel(self.vehicle_aero)
        
        # Exotic propulsion integration
        self.exotic_propulsion = None
        self.exotic_config = None
        
        # Control system reference
        self.control_system = None
        
        # Environment
        self.wind_velocity = Vector3D()
        self.gust_model = None
        
        # Data recording
        self.record_detailed = False
        self.detailed_data: List[Dict] = []
    
    def add_celestial_body(self, body: CelestialBody):
        self.celestial_bodies.append(body)
    
    def set_exotic_propulsion(self, config):
        """Integrate exotic propulsion (antigravity, etc.)"""
        from propulsion.exotic_physics import ExoticPropulsionSimulator, AntigravityFieldConfiguration
        self.exotic_propulsion = ExoticPropulsionSimulator()
        self.exotic_config = config
        if hasattr(config, 'field_strength'):
            self.exotic_propulsion.add_gravity_lowering(
                field_strength=config.field_strength,
                energy_density=getattr(config, 'energy_density', 1e15)
            )
    
    def set_control_system(self, control_system):
        """Attach a control/guidance system"""
        self.control_system = control_system
    
    def set_wind(self, wind: Vector3D, gust_model=None):
        """Set wind conditions"""
        self.wind_velocity = wind
        self.gust_model = gust_model
    
    def get_gravitational_acceleration(self, position: Vector3D) -> Vector3D:
        """Sum all gravitational influences"""
        total_accel = Vector3D()
        
        for body in self.celestial_bodies:
            body_field = GravitationalField(body.mass, Vector3D())
            r = position.magnitude()
            if r > 0:
                accel = body_field.gravity_acceleration(position)
                total_accel = total_accel + accel
                
        return total_accel
    
    def get_atmospheric_properties(self, altitude: float):
        """Get density, pressure, temperature, speed of sound"""
        return get_atmospheric_properties(altitude)
    
    def compute_derivatives(self, state: VTOLStateVector, t: float, 
                           controls: Dict) -> Tuple[Vector3D, Vector3D, Vector3D]:
        """
        Compute state derivatives for VTOL aircraft
        Returns: (velocity, acceleration, angular_acceleration)
        """
        position = state.position
        velocity = state.velocity
        mass = state.mass
        
        # Altitude
        altitude = position.magnitude() - 6371000  # Earth radius
        
        # Atmospheric properties
        density, pressure, temp, sos = self.get_atmospheric_properties(altitude)
        
        # Relative velocity (air-relative)
        rel_velocity = velocity - self.wind_velocity
        
        # Gravitational acceleration
        gravity_accel = self.get_gravitational_acceleration(position)
        
        # Exotic propulsion effects (antigravity, etc.)
        exotic_accel = Vector3D()
        if self.exotic_propulsion and self.exotic_config:
            effects = self.exotic_propulsion.calculate_net_effects(mass, altitude)
            # Apply as effective gravity reduction
            gravity_reduction = effects['effective_gravity'] / mass if mass > 0 else 0
            exotic_accel = gravity_accel * (gravity_reduction / 9.81)
        
        # Aerodynamic forces (in body frame)
        aero_force_body, aero_moment_body = self.aero_model.compute_forces_moments(
            state, controls, self.params.time_step
        )
        
        # Transform aerodynamic force to world frame
        aero_force_world = state.to_world_frame(aero_force_body)
        
        # Total acceleration in world frame
        total_accel = gravity_accel + aero_force_world * (1.0 / mass) + exotic_accel
        
        # Angular acceleration (simplified - using moment of inertia estimates)
        # Ixx, Iyy, Izz estimates based on mass distribution
        ixx = mass * (self.vehicle_aero.reference_span / 4)**2
        iyy = mass * (self.vehicle_aero.reference_chord / 2)**2
        izz = ixx + iyy
        
        angular_accel = Vector3D(
            aero_moment_body.x / ixx,
            aero_moment_body.y / iyy,
            aero_moment_body.z / izz
        )
        
        # Record detailed data if enabled
        if self.record_detailed:
            self.detailed_data.append({
                'time': t,
                'position': (position.x, position.y, position.z),
                'velocity': (velocity.x, velocity.y, velocity.z),
                'orientation': (state.roll, state.pitch, state.yaw),
                'flight_phase': self.aero_model.get_flight_phase().value,
                'density': density,
                'rel_velocity_mag': rel_velocity.magnitude(),
                'aero_force': (aero_force_world.x, aero_force_world.y, aero_force_world.z),
                'gravity': (gravity_accel.x, gravity_accel.y, gravity_accel.z),
                'exotic_accel': (exotic_accel.x, exotic_accel.y, exotic_accel.z),
                'battery_energy': state.battery_energy,
                'controls': controls.copy()
            })
        
        return rel_velocity, total_accel, angular_accel
    
    def rk4_step(self, state: VTOLStateVector, dt: float, 
                 controls: Dict) -> VTOLStateVector:
        """RK4 integration step for VTOL state"""
        t = state.time
        
        # k1
        v1, a1, aa1 = self.compute_derivatives(state, t, controls)
        
        # k2 state
        state_k2 = VTOLStateVector(
            position=state.position + v1 * (dt/2),
            velocity=state.velocity + a1 * (dt/2),
            mass=state.mass,
            fuel=state.fuel,
            time=t + dt/2,
            roll=state.roll + state.roll_rate * (dt/2),
            pitch=state.pitch + state.pitch_rate * (dt/2),
            yaw=state.yaw + state.yaw_rate * (dt/2),
            roll_rate=state.roll_rate + aa1.x * (dt/2),
            pitch_rate=state.pitch_rate + aa1.y * (dt/2),
            yaw_rate=state.yaw_rate + aa1.z * (dt/2),
            rotor_rpms=state.rotor_rpms.copy(),
            rotor_collectives=state.rotor_collectives.copy(),
            rotor_tilts=state.rotor_tilts.copy(),
            flight_phase=state.flight_phase,
            battery_energy=state.battery_energy,
            max_battery_energy=state.max_battery_energy
        )
        v2, a2, aa2 = self.compute_derivatives(state_k2, t + dt/2, controls)
        
        # k3 state
        state_k3 = VTOLStateVector(
            position=state.position + v2 * (dt/2),
            velocity=state.velocity + a2 * (dt/2),
            mass=state.mass,
            fuel=state.fuel,
            time=t + dt/2,
            roll=state.roll + (state.roll_rate + aa1.x * dt/2) * (dt/2),
            pitch=state.pitch + (state.pitch_rate + aa1.y * dt/2) * (dt/2),
            yaw=state.yaw + (state.yaw_rate + aa1.z * dt/2) * (dt/2),
            roll_rate=state.roll_rate + aa2.x * (dt/2),
            pitch_rate=state.pitch_rate + aa2.y * (dt/2),
            yaw_rate=state.yaw_rate + aa2.z * (dt/2),
            rotor_rpms=state.rotor_rpms.copy(),
            rotor_collectives=state.rotor_collectives.copy(),
            rotor_tilts=state.rotor_tilts.copy(),
            flight_phase=state.flight_phase,
            battery_energy=state.battery_energy,
            max_battery_energy=state.max_battery_energy
        )
        v3, a3, aa3 = self.compute_derivatives(state_k3, t + dt/2, controls)
        
        # k4 state
        state_k4 = VTOLStateVector(
            position=state.position + v3 * dt,
            velocity=state.velocity + a3 * dt,
            mass=state.mass,
            fuel=state.fuel,
            time=t + dt,
            roll=state.roll + (state.roll_rate + aa2.x * dt/2) * dt,
            pitch=state.pitch + (state.pitch_rate + aa2.y * dt/2) * dt,
            yaw=state.yaw + (state.yaw_rate + aa2.z * dt/2) * dt,
            roll_rate=state.roll_rate + aa3.x * dt,
            pitch_rate=state.pitch_rate + aa3.y * dt,
            yaw_rate=state.yaw_rate + aa3.z * dt,
            rotor_rpms=state.rotor_rpms.copy(),
            rotor_collectives=state.rotor_collectives.copy(),
            rotor_tilts=state.rotor_tilts.copy(),
            flight_phase=state.flight_phase,
            battery_energy=state.battery_energy,
            max_battery_energy=state.max_battery_energy
        )
        v4, a4, aa4 = self.compute_derivatives(state_k4, t + dt, controls)
        
        # Combine
        new_position = state.position + (v1 + v2*2 + v3*2 + v4) * (dt/6)
        new_velocity = state.velocity + (a1 + a2*2 + a3*2 + a4) * (dt/6)
        
        new_roll = state.roll + (state.roll_rate + (aa1.x + 2*aa2.x + 2*aa3.x + aa4.x)/6 * dt) * dt
        new_pitch = state.pitch + (state.pitch_rate + (aa1.y + 2*aa2.y + 2*aa3.y + aa4.y)/6 * dt) * dt
        new_yaw = state.yaw + (state.yaw_rate + (aa1.z + 2*aa2.z + 2*aa3.z + aa4.z)/6 * dt) * dt
        
        new_roll_rate = state.roll_rate + (aa1.x + 2*aa2.x + 2*aa3.x + aa4.x) * (dt/6)
        new_pitch_rate = state.pitch_rate + (aa1.y + 2*aa2.y + 2*aa3.y + aa4.y) * (dt/6)
        new_yaw_rate = state.yaw_rate + (aa1.z + 2*aa2.z + 2*aa3.z + aa4.z) * (dt/6)
        
        # Update flight phase
        new_flight_phase = self.aero_model.get_flight_phase()
        
        # Battery energy consumption - compute density from altitude
        altitude = state.position.magnitude() - 6371000
        density, _, _, _ = self.get_atmospheric_properties(altitude)
        power_draw = self._compute_power_draw(controls, density)
        new_battery = max(0, state.battery_energy - power_draw * dt)
        
        return VTOLStateVector(
            position=new_position,
            velocity=new_velocity,
            mass=state.mass,
            fuel=state.fuel,
            time=t + dt,
            roll=new_roll,
            pitch=new_pitch,
            yaw=new_yaw,
            roll_rate=new_roll_rate,
            pitch_rate=new_pitch_rate,
            yaw_rate=new_yaw_rate,
            rotor_rpms=state.rotor_rpms.copy(),
            rotor_collectives=state.rotor_collectives.copy(),
            rotor_tilts=state.rotor_tilts.copy(),
            flight_phase=new_flight_phase,
            battery_energy=new_battery,
            max_battery_energy=state.max_battery_energy
        )
    
    def _compute_power_draw(self, controls: Dict, density: float) -> float:
        """Compute total electrical power draw from rotors"""
        total_power = 0.0
        for i, rotor_config in enumerate(self.vehicle_aero.rotors):
            rpm = controls.get(f'rotor_{i}_rpm', 0)
            if rpm > 0:
                # Simplified power model
                omega = rpm / 60.0 * 2.0 * math.pi
                disk_area = rotor_config.disk_area
                tip_speed = omega * rotor_config.radius
                # P ~ ρ * A * (ΩR)^3 * solidity * Cd
                power = 0.5 * density * disk_area * tip_speed**3 * rotor_config.solidity * 0.01
                total_power += power * rotor_config.count
        return total_power
    
    def simulate(self, initial_state: VTOLStateVector, 
                 control_schedule: Callable[[float, VTOLStateVector], Dict],
                 duration: float = None) -> List[VTOLStateVector]:
        """
        Run full VTOL trajectory simulation with control schedule
        control_schedule(t, state) -> Dict of control inputs
        """
        if duration is None:
            duration = self.params.max_time
            
        dt = self.params.time_step
        num_steps = int(duration / dt)
        
        states = [initial_state.copy()]
        current_state = initial_state.copy()
        
        for step in range(num_steps):
            t = step * dt
            
            # Get controls from schedule
            controls = control_schedule(t, current_state)
            
            # Integrate
            current_state = self.rk4_step(current_state, dt, controls)
            states.append(current_state.copy())
            
            # Check termination
            if self._check_termination(current_state):
                break
                
        return states
    
    def _check_termination(self, state: VTOLStateVector) -> bool:
        """Check simulation termination conditions"""
        altitude = state.position.magnitude() - 6371000
        
        # Crashed
        if altitude < 0.5:
            return True
            
        # Max time
        if state.time >= self.params.max_time:
            return True
            
        # Battery depleted
        if state.battery_energy <= 0 and state.fuel <= 0:
            return True
            
        # Mass depleted
        if state.mass <= 0:
            return True
            
        return False
    
    def get_detailed_data(self) -> List[Dict]:
        """Get detailed simulation data"""
        return self.detailed_data
    
    def clear_detailed_data(self):
        self.detailed_data.clear()


def create_vtol_initial_state(vehicle_aero: VehicleAerodynamics,
                              mass: float = 1500,
                              battery_energy: float = 500e6,  # 500 MJ ~ 140 kWh
                              position: Vector3D = None,
                              velocity: Vector3D = None,
                              initial_altitude: float = 1.0) -> VTOLStateVector:
    """Create initial state for VTOL simulation"""
    if position is None:
        earth = CelestialBody.earth()
        position = Vector3D(earth.radius + initial_altitude, 0, 0)
    if velocity is None:
        velocity = Vector3D()
    
    num_rotors = len(vehicle_aero.rotors)
    
    return VTOLStateVector(
        position=position,
        velocity=velocity,
        mass=mass,
        fuel=0.0,  # Electric
        time=0.0,
        roll=0.0,
        pitch=0.0,
        yaw=0.0,
        roll_rate=0.0,
        pitch_rate=0.0,
        yaw_rate=0.0,
        rotor_rpms=[0.0] * num_rotors,
        rotor_collectives=[0.0] * num_rotors,
        rotor_tilts=[0.0] * num_rotors,
        flight_phase=FlightPhase.GROUND,
        battery_energy=battery_energy,
        max_battery_energy=battery_energy
    )


def hover_control_schedule(target_altitude: float = 10.0,
                           target_position: Vector3D = None) -> Callable:
    """Generate a hover control schedule with attitude stabilization"""
    def schedule(t: float, state: VTOLStateVector) -> Dict:
        controls = {}
        
        # Altitude hold with PI
        altitude = state.position.magnitude() - 6371000
        alt_error = target_altitude - altitude
        
        # Feedforward: base collective for hover at 3500 RPM
        base_collective = 0.0874
        
        # PI feedback
        kp_alt = 0.3
        ki_alt = 0.05
        
        if not hasattr(schedule, 'alt_integral'):
            schedule.alt_integral = 0.0
        
        dt = 0.1
        schedule.alt_integral += alt_error * dt
        schedule.alt_integral = max(-3.0, min(3.0, schedule.alt_integral))
        
        collective_base = base_collective + kp_alt * alt_error + ki_alt * schedule.alt_integral
        collective_base = max(0.05, min(0.22, collective_base))
        
        # Attitude stabilization (PD control)
        # Target: level attitude (pitch=0, roll=0)
        kp_att = 0.5
        kd_att = 0.1
        
        pitch_error = -state.pitch  # Target pitch = 0
        roll_error = -state.roll    # Target roll = 0
        
        pitch_rate = state.pitch_rate
        roll_rate = state.roll_rate
        
        pitch_control = kp_att * pitch_error - kd_att * pitch_rate
        roll_control = kp_att * roll_error - kd_att * roll_rate
        
        # Limit attitude control authority
        pitch_control = max(-0.1, min(0.1, pitch_control))
        roll_control = max(-0.1, min(0.1, roll_control))
        
        # Distribute collective to 4 lift rotors (indices 0-3) with differential for attitude
        # Rotor layout: 0=FL, 1=FR, 2=RL, 3=RR, 4=pusher
        controls = {}
        for i in range(5):
            controls[f'rotor_{i}_rpm'] = 3500
            controls[f'rotor_{i}_tilt'] = 0.0
        
        # Lift rotors (0-3) with differential collective for attitude
        # Pitch: positive = nose up = more collective on rear (2,3)
        # Roll: positive = right wing down = more collective on right (1,3)
        collective_fl = collective_base - pitch_control - roll_control  # Front Left
        collective_fr = collective_base - pitch_control + roll_control  # Front Right
        collective_rl = collective_base + pitch_control - roll_control  # Rear Left
        collective_rr = collective_base + pitch_control + roll_control  # Rear Right
        
        collectives = [collective_fl, collective_fr, collective_rl, collective_rr]
        for i, c in enumerate(collectives):
            controls[f'rotor_{i}_collective'] = max(0.05, min(0.22, c))
        
        # Pusher prop (rotor 4) - idle in hover
        controls[f'rotor_4_collective'] = 0.02
        
        # Position hold (simplified)
        if target_position:
            pos_error = target_position - state.position
            if pos_error.magnitude() > 1.0:
                pass
        
        return controls
    
    return schedule


def transition_control_schedule(transition_duration: float = 20.0,
                                target_speed: float = 35.0) -> Callable:
    """Generate a hover-to-forward transition control schedule"""
    def schedule(t: float, state: VTOLStateVector) -> Dict:
        controls = {}
        
        # Transition progress (0 to 1)
        progress = min(1.0, t / transition_duration)
        
        # Tilt rotors forward progressively
        target_tilt = math.radians(90 * progress)  # 0 to 90 degrees
        
        # RPM increases during transition
        base_rpm = 3000
        max_rpm = 5000
        target_rpm = base_rpm + (max_rpm - base_rpm) * progress
        
        # Collective decreases as wing takes load
        base_collective = 0.15
        min_collective = 0.02
        target_collective = base_collective - (base_collective - min_collective) * progress
        
        # Tilt rotors if they support it (need access to vehicle config)
        # This is a closure issue - we'll set tilt for all rotors
        pass
        
        for i in range(len(state.rotor_rpms)):
            controls[f'rotor_{i}_rpm'] = target_rpm
            controls[f'rotor_{i}_collective'] = target_collective
            
            # Tilt rotors if they support it
            # Check if vehicle has tilt capability (simplified: tilt all)
            if i < len(state.rotor_tilts):
                controls[f'rotor_{i}_tilt'] = target_tilt
        
        # Pitch down to accelerate
        controls['pitch'] = -math.radians(10 * progress)
        
        return controls
    
    return schedule


def create_vtol_simulator(vehicle_type: str = 'evtol') -> Tuple[VTOLTrajectorySimulator, VehicleAerodynamics]:
    """Factory function to create VTOL simulator with specified vehicle"""
    if vehicle_type == 'evtol':
        vehicle = create_evtol_config()
    elif vehicle_type == 'tiltrotor':
        vehicle = create_tiltrotor_config()
    elif vehicle_type == 'ducted_fan':
        vehicle = create_ducted_fan_config()
    elif vehicle_type == 'vectored_thrust':
        vehicle = create_vectored_thrust_config()
    else:
        vehicle = create_evtol_config()
    
    sim = VTOLTrajectorySimulator(vehicle_aero=vehicle)
    return sim, vehicle


# Example VTOL mission simulations
def simulate_vtol_mission(vehicle_type: str = 'evtol',
                          mission_profile: str = 'hover_transition_cruise',
                          duration: float = 300.0) -> List[VTOLStateVector]:
    """Run a complete VTOL mission simulation"""
    sim, vehicle = create_vtol_simulator(vehicle_type)
    earth = CelestialBody.earth()
    sim.add_celestial_body(earth)
    
    initial_state = create_vtol_initial_state(
        vehicle,
        mass=1500 if vehicle_type != 'vectored_thrust' else 8000,
        battery_energy=500e6 if vehicle_type != 'vectored_thrust' else 0,
        position=Vector3D(earth.radius, 0, 0)
    )
    
    if mission_profile == 'hover_transition_cruise':
        # Phase 1: Hover (0-30s)
        # Phase 2: Transition (30-50s)
        # Phase 3: Cruise (50s+)
        def control_schedule(t, state):
            if t < 30:
                return hover_control_schedule(10.0)(t, state)
            elif t < 50:
                return transition_control_schedule(20.0, 35.0)(t - 30, state)
            else:
                # Cruise controls
                controls = {}
                for i in range(len(state.rotor_rpms)):
                    controls[f'rotor_{i}_rpm'] = 5000
                    controls[f'rotor_{i}_collective'] = 0.02
                    controls[f'rotor_{i}_tilt'] = math.radians(90)
                controls['pitch'] = math.radians(-2)
                return controls
    elif mission_profile == 'vertical_takeoff_landing':
        def control_schedule(t, state):
            altitude = state.position.magnitude() - 6371000
            if t < 10:
                # Takeoff
                controls = hover_control_schedule(20.0)(t, state)
                for i in range(len(state.rotor_rpms)):
                    controls[f'rotor_{i}_rpm'] = 4000
                    controls[f'rotor_{i}_collective'] = 0.2
                return controls
            elif t < 60:
                # Hover at altitude
                return hover_control_schedule(20.0)(t, state)
            else:
                # Land
                controls = hover_control_schedule(max(0, 20 - (t-60)*0.5))(t, state)
                return controls
    else:
        # Default hover
        control_schedule = hover_control_schedule(10.0)
    
    sim.record_detailed = True
    states = sim.simulate(initial_state, control_schedule, duration)
    return states, sim.get_detailed_data()