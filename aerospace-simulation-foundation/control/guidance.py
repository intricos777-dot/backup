# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Control Systems Simulation Module
Implements autopilot, guidance, and control algorithms
Includes VTOL/Flying Car specific guidance for hover, transition, and forward flight
"""

import math
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Callable, Dict
from enum import Enum
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D
from physics import FlightPhase, RotorType
from propulsion.trajectory import StateVector, VTOLStateVector

@dataclass
class ControlCommand:
    """Represents a control command to the vehicle"""
    thrust: float          # N
    pitch: float          # radians
    yaw: float            # radians
    roll: float           # radians
    gimbal: float         # engine gimbal angle
    timestamp: float

@dataclass
class GuidanceState:
    """Current guidance state"""
    current_state: StateVector
    target_state: StateVector
    closest_approach: float = float('inf')
    time_to_go: float = 0.0

class PIDController:
    """PID controller for attitude control"""
    
    def __init__(self, kp: float, ki: float, kd: float, 
                 output_limits: Tuple[float, float] = (-1, 1)):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.output_min, self.output_max = output_limits
        self.integral = 0.0
        self.previous_error = 0.0
    
    def update(self, error: float, dt: float) -> float:
        """Calculate PID output"""
        # Proportional term
        p = self.kp * error
        
        # Integral term
        self.integral += error * dt
        i = self.ki * self.integral
        
        # Derivative term
        d = self.kd * (error - self.previous_error) / dt
        self.previous_error = error
        
        # Combine and limit
        output = p + i + d
        output = max(self.output_min, min(self.output_max, output))
        
        return output
    
    def reset(self):
        """Reset integral and previous error"""
        self.integral = 0.0
        self.previous_error = 0.0

class GuidanceSystem:
    """
    Guidance algorithms for trajectory planning and execution
    """
    
    def __init__(self):
        self.controllers = {
            'pitch': PIDController(kp=0.5, ki=0.1, kd=0.05),
            'yaw': PIDController(kp=0.5, ki=0.1, kd=0.05),
            'roll': PIDController(kp=0.3, ki=0.05, kd=0.02),
            'throttle': PIDController(kp=0.8, ki=0.2, kd=0.1, output_limits=(0, 1))
        }
    
    def guidance_command(self, current: StateVector, 
                        target: Vector3D,
                        dt: float = 0.1) -> ControlCommand:
        """
        Generate guidance command to reach target position
        """
        # Position error
        pos_error = target - current.position
        
        # Velocity error  
        vel_error = Vector3D() - current.velocity  # Target velocity = 0 for hold
        
        # Required acceleration (PD controller)
        kp_pos = 0.1
        kp_vel = 0.2
        
        required_acc = pos_error * kp_pos + vel_error * kp_vel
        
        # Compute thrust magnitude needed
        thrust_needed = current.mass * required_acc.magnitude()
        
        # Compute attitude angles
        pitch = math.atan2(pos_error.y, pos_error.z) if pos_error.z != 0 else 0
        yaw = math.atan2(pos_error.x, pos_error.z) if pos_error.z != 0 else 0
        roll = 0.0
        
        # Update throttle controller
        throttle_cmd = self.controllers['throttle'].update(
            thrust_needed / 100000.0, dt  # Normalize to ~0-1
        )
        
        return ControlCommand(
            thrust=max(0, throttle_cmd * 100000),
            pitch=pitch,
            yaw=yaw,
            roll=roll,
            gimbal=0,
            timestamp=current.time
        )
    
    def homing_guidance(self, observer_state: StateVector,
                        target_state: StateVector,
                        max_miss_distance: float = 100.0) -> Optional[StateVector]:
        """
        Compute intercept trajectory (homing guidance)
        Returns predicted intercept point or None if no viable trajectory
        """
        r_vec = target_state.position - observer_state.position
        r_mag = r_vec.magnitude()
        
        if r_mag < 1000:  # Already at target
            return observer_state
        
        # Relative velocity
        v_rel = observer_state.velocity - target_state.velocity
        
        # Predict impact point
        # Assuming observer maintains current velocity and target maintains current velocity
        time_to_intercept = r_mag / max(1.0, v_rel.magnitude())
        
        predicted_target_pos = target_state.position + target_state.velocity * time_to_intercept
        
        return predicted_target_pos
    
    def launch_guidance(self, current: StateVector,
                        target_apogee: float,
                        earth_radius: float = 6371000) -> ControlCommand:
        """
        Launch guidance - pitch program for gravity turn
        """
        altitude = current.position.magnitude() - earth_radius
        velocity = current.velocity.magnitude()
        
        # Simple pitch program - start vertical, gradually roll
        if altitude < 10000:
            pitch_cmd = math.pi/2  # Vertical
        elif altitude < 50000:
            pitch_cmd = math.pi/2 - (altitude / 50000.0) * (math.pi/4)  # Gradually lower
        else:
            pitch_cmd = 0.1  # Near horizontal
        
        # Throttle based on dynamic pressure and gravity
        # Simple model: throttle up to avoid excessive G-load
        g_load = velocity**2 / earth_radius / 9.81
        throttle = min(1.0, max(0.5, 1.0 - (g_load - 1.0) * 0.5))
        
        return ControlCommand(
            thrust=throttle * 100000,
            pitch=pitch_cmd,
            yaw=0,
            roll=0,
            gimbal=math.radians(5),  # Slight gimbal
            timestamp=current.time
        )

class CommandProcessor:
    """Process and validate control commands"""
    
    def __init__(self, max_thrust: float = 1500000):
        self.max_thrust = max_thrust
        self.commands: List[ControlCommand] = []
    
    def process(self, command: ControlCommand) -> ControlCommand:
        """Validate and process command"""
        # Clamp thrust
        command.thrust = max(0, min(self.max_thrust, command.thrust))
        
        # Clamp angles
        command.pitch = max(-math.pi, min(math.pi, command.pitch))
        command.yaw = max(-math.pi, min(math.pi, command.yaw))
        command.roll = max(-math.pi, min(math.pi, command.roll))
        command.gimbal = max(-math.radians(10), min(math.radians(10), command.gimbal))
        
        self.commands.append(command)
        return command
    
    def execute(self, state: StateVector, command: ControlCommand) -> StateVector:
        """
        Execute command and return new state
        This is a simplified physics model
        """
        # Convert attitude to acceleration vector
        # Assuming vehicle points in local Y axis when pitch=0, yaw=0
        thrust_vec = Vector3D(
            command.thrust * math.sin(command.pitch),
            command.thrust * math.cos(command.pitch),
            command.thrust * math.sin(command.yaw)
        )
        
        # Simple integration - in reality would use proper rotation matrices
        acceleration = thrust_vec / state.mass
        
        dt = 0.1  # Time step
        new_velocity = state.velocity + acceleration * dt
        new_position = state.position + state.velocity * dt + 0.5 * acceleration * dt**2
        
        return StateVector(
            position=new_position,
            velocity=new_velocity,
            mass=state.mass,
            fuel=state.fuel,
            time=state.time + dt
        )

# Flight mode enumeration
class FlightMode(Enum):
    IDLE = "idle"
    LAUNCH = "launch"
    ASCENT = "ascent"
    COAST = "coast"
    ORBIT_INSERTION = "orbit_insertion"
    DEORBIT = "deorbit"
    LANDED = "landed"
    EMERGENCY = "emergency"


# ============================================================================
# VTOL / Flying Car Specific Guidance
# ============================================================================

class VTOLFlightMode(Enum):
    """VTOL-specific flight modes"""
    GROUND_IDLE = "ground_idle"
    PRE_FLIGHT = "pre_flight"
    VERTICAL_TAKEOFF = "vertical_takeoff"
    HOVER = "hover"
    HOVER_TAXI = "hover_taxi"
    TRANSITION_TO_FORWARD = "transition_to_forward"
    FORWARD_FLIGHT = "forward_flight"
    CRUISE = "cruise"
    TRANSITION_TO_HOVER = "transition_to_hover"
    VERTICAL_LANDING = "vertical_landing"
    GROUND_ROLL = "ground_roll"
    EMERGENCY_HOVER = "emergency_hover"
    EMERGENCY_LAND = "emergency_land"
    AUTO_ROTATION = "auto_rotation"


@dataclass
class VTOLControlCommand:
    """Extended control command for VTOL aircraft with per-rotor controls"""
    # Vehicle-level commands
    collective: float = 0.0        # Overall thrust collective (0-1)
    pitch: float = 0.0             # Pitch attitude command (rad)
    roll: float = 0.0              # Roll attitude command (rad)
    yaw: float = 0.0               # Yaw rate command (rad/s)
    throttle: float = 0.0          # Overall throttle (0-1)
    
    # Per-rotor commands (for differential control)
    rotor_collectives: List[float] = field(default_factory=list)
    rotor_cyclic_lon: List[float] = field(default_factory=list)
    rotor_cyclic_lat: List[float] = field(default_factory=list)
    rotor_tilts: List[float] = field(default_factory=list)
    rotor_rpms: List[float] = field(default_factory=list)
    
    # Exotic propulsion
    antigravity_level: float = 0.0  # 0-1 antigravity assist level
    
    # Metadata
    flight_mode: VTOLFlightMode = VTOLFlightMode.GROUND_IDLE
    timestamp: float = 0.0
    
    def to_dict(self, num_rotors: int) -> Dict:
        """Convert to dictionary for simulator"""
        cmd = {}
        for i in range(num_rotors):
            cmd[f'rotor_{i}_collective'] = self.rotor_collectives[i] if i < len(self.rotor_collectives) else self.collective
            cmd[f'rotor_{i}_cyclic_lon'] = self.rotor_cyclic_lon[i] if i < len(self.rotor_cyclic_lon) else 0.0
            cmd[f'rotor_{i}_cyclic_lat'] = self.rotor_cyclic_lat[i] if i < len(self.rotor_cyclic_lat) else 0.0
            cmd[f'rotor_{i}_tilt'] = self.rotor_tilts[i] if i < len(self.rotor_tilts) else 0.0
            cmd[f'rotor_{i}_rpm'] = self.rotor_rpms[i] if i < len(self.rotor_rpms) else 0.0
        return cmd


@dataclass
class VTOLGuidanceState:
    """Guidance state for VTOL operations"""
    current_state: VTOLStateVector
    target_position: Vector3D = field(default_factory=lambda: Vector3D())
    target_velocity: Vector3D = field(default_factory=lambda: Vector3D())
    target_altitude: float = 0.0
    target_heading: float = 0.0
    target_speed: float = 0.0
    flight_mode: VTOLFlightMode = VTOLFlightMode.GROUND_IDLE
    waypoint_index: int = 0
    waypoints: List[Vector3D] = field(default_factory=list)
    transition_progress: float = 0.0  # 0 = hover, 1 = forward flight
    energy_remaining: float = 0.0
    estimated_range: float = 0.0


class VTOLPIDController:
    """Multi-axis PID controller for VTOL attitude and position control"""
    
    def __init__(self):
        # Position controllers (outer loop)
        self.pos_x = PIDController(kp=0.5, ki=0.05, kd=0.2, output_limits=(-10, 10))
        self.pos_y = PIDController(kp=0.5, ki=0.05, kd=0.2, output_limits=(-10, 10))
        self.pos_z = PIDController(kp=1.0, ki=0.1, kd=0.3, output_limits=(-15, 15))
        
        # Velocity controllers (middle loop)
        self.vel_x = PIDController(kp=0.8, ki=0.1, kd=0.05, output_limits=(-math.pi/4, math.pi/4))
        self.vel_y = PIDController(kp=0.8, ki=0.1, kd=0.05, output_limits=(-math.pi/4, math.pi/4))
        self.vel_z = PIDController(kp=1.5, ki=0.2, kd=0.1, output_limits=(-1, 1))
        
        # Attitude controllers (inner loop)
        self.att_roll = PIDController(kp=4.0, ki=0.2, kd=0.1, output_limits=(-1, 1))
        self.att_pitch = PIDController(kp=4.0, ki=0.2, kd=0.1, output_limits=(-1, 1))
        self.att_yaw = PIDController(kp=2.0, ki=0.1, kd=0.05, output_limits=(-1, 1))
        
        # Rate controllers (inner-most loop)
        self.rate_roll = PIDController(kp=0.5, ki=0.05, kd=0.01, output_limits=(-1, 1))
        self.rate_pitch = PIDController(kp=0.5, ki=0.05, kd=0.01, output_limits=(-1, 1))
        self.rate_yaw = PIDController(kp=0.3, ki=0.03, kd=0.005, output_limits=(-1, 1))
    
    def update_position(self, pos_error: Vector3D, vel_error: Vector3D, dt: float) -> Tuple[float, float, float]:
        """Outer loop: position -> velocity commands"""
        vel_cmd_x = self.pos_x.update(pos_error.x, dt)
        vel_cmd_y = self.pos_y.update(pos_error.y, dt)
        vel_cmd_z = self.pos_z.update(pos_error.z, dt)
        return vel_cmd_x, vel_cmd_y, vel_cmd_z
    
    def update_velocity(self, vel_cmd: Vector3D, vel_actual: Vector3D, dt: float) -> Tuple[float, float, float]:
        """Middle loop: velocity -> attitude commands"""
        pitch_cmd = self.vel_x.update(vel_cmd.x - vel_actual.x, dt)
        roll_cmd = -self.vel_y.update(vel_cmd.y - vel_actual.y, dt)  # Negative for right-hand rule
        thrust_cmd = self.vel_z.update(vel_cmd.z - vel_actual.z, dt)
        return roll_cmd, pitch_cmd, thrust_cmd
    
    def update_attitude(self, att_cmd: Vector3D, att_actual: Vector3D, rates: Vector3D, dt: float) -> Tuple[float, float, float]:
        """Inner loop: attitude -> rate commands"""
        roll_rate_cmd = self.att_roll.update(att_cmd.x - att_actual.x, dt)
        pitch_rate_cmd = self.att_pitch.update(att_cmd.y - att_actual.y, dt)
        yaw_rate_cmd = self.att_yaw.update(att_cmd.z - att_actual.z, dt)
        
        # Rate damping
        roll_out = self.rate_roll.update(roll_rate_cmd - rates.x, dt)
        pitch_out = self.rate_pitch.update(pitch_rate_cmd - rates.y, dt)
        yaw_out = self.rate_yaw.update(yaw_rate_cmd - rates.z, dt)
        
        return roll_out, pitch_out, yaw_out
    
    def reset_all(self):
        for ctrl in [self.pos_x, self.pos_y, self.pos_z,
                     self.vel_x, self.vel_y, self.vel_z,
                     self.att_roll, self.att_pitch, self.att_yaw,
                     self.rate_roll, self.rate_pitch, self.rate_yaw]:
            ctrl.reset()


class VTOLGuidanceSystem:
    """
    Complete VTOL guidance system with mode-specific logic
    Handles hover, transition, forward flight, and landing
    """
    
    def __init__(self, vehicle_config=None):
        self.vehicle_config = vehicle_config
        self.controllers = VTOLPIDController()
        self.current_mode = VTOLFlightMode.GROUND_IDLE
        self.mode_start_time = 0.0
        
        # Transition parameters
        self.transition_duration = 20.0  # seconds
        self.transition_start_speed = 5.0  # m/s
        self.transition_end_speed = 35.0  # m/s
        self.transition_tilt_rate = math.radians(45) / 20  # rad/s
        
        # Hover parameters
        self.hover_height = 10.0  # m
        self.hover_tolerance = 0.5  # m
        
        # Landing parameters
        self.descent_rate = -2.0  # m/s
        self.final_descent_rate = -0.5  # m/s
        self.landing_tolerance = 0.2  # m
        
        # Safety limits
        self.max_bank_angle = math.radians(30)
        self.max_pitch_angle = math.radians(25)
        self.max_climb_rate = 10.0
        self.max_descent_rate = 5.0
        self.max_yaw_rate = math.radians(30)
        
        # Mission
        self.mission_waypoints: List[Vector3D] = []
        self.current_waypoint = 0
        
        # Exotic propulsion integration
        self.antigravity_available = False
        self.antigravity_max_level = 0.3  # Max 30% weight reduction
        
    def set_mode(self, mode: VTOLFlightMode, current_time: float):
        """Change flight mode"""
        self.current_mode = mode
        self.mode_start_time = current_time
        self.controllers.reset_all()
    
    def set_mission(self, waypoints: List[Vector3D]):
        """Set mission waypoints"""
        self.mission_waypoints = waypoints
        self.current_waypoint = 0
    
    def set_antigravity(self, available: bool, max_level: float = 0.3):
        """Enable antigravity assist"""
        self.antigravity_available = available
        self.antigravity_max_level = max_level
    
    def compute_guidance(self, state: VTOLStateVector, dt: float) -> VTOLControlCommand:
        """Main guidance computation - dispatches to mode-specific logic"""
        
        altitude = state.position.magnitude() - 6371000
        velocity_body = state.to_body_frame(state.velocity)
        speed = velocity_body.magnitude()
        horizontal_speed = math.sqrt(velocity_body.x**2 + velocity_body.y**2)
        
        # Get target based on current mode
        target_pos = self._get_target_position(state)
        target_vel = self._get_target_velocity(state)
        
        # Dispatch to mode-specific guidance
        if self.current_mode == VTOLFlightMode.GROUND_IDLE:
            return self._guidance_ground_idle(state, dt)
        elif self.current_mode == VTOLFlightMode.PRE_FLIGHT:
            return self._guidance_pre_flight(state, dt)
        elif self.current_mode == VTOLFlightMode.VERTICAL_TAKEOFF:
            return self._guidance_vertical_takeoff(state, dt, altitude)
        elif self.current_mode == VTOLFlightMode.HOVER:
            return self._guidance_hover(state, dt, altitude, target_pos)
        elif self.current_mode == VTOLFlightMode.HOVER_TAXI:
            return self._guidance_hover_taxi(state, dt, altitude, target_pos, target_vel)
        elif self.current_mode == VTOLFlightMode.TRANSITION_TO_FORWARD:
            return self._guidance_transition_forward(state, dt, altitude, horizontal_speed)
        elif self.current_mode == VTOLFlightMode.FORWARD_FLIGHT:
            return self._guidance_forward_flight(state, dt, altitude, target_pos, target_vel)
        elif self.current_mode == VTOLFlightMode.CRUISE:
            return self._guidance_cruise(state, dt, altitude, target_pos, target_vel)
        elif self.current_mode == VTOLFlightMode.TRANSITION_TO_HOVER:
            return self._guidance_transition_hover(state, dt, altitude, horizontal_speed)
        elif self.current_mode == VTOLFlightMode.VERTICAL_LANDING:
            return self._guidance_vertical_landing(state, dt, altitude)
        elif self.current_mode == VTOLFlightMode.EMERGENCY_HOVER:
            return self._guidance_emergency_hover(state, dt, altitude)
        elif self.current_mode == VTOLFlightMode.EMERGENCY_LAND:
            return self._guidance_emergency_land(state, dt, altitude)
        elif self.current_mode == VTOLFlightMode.AUTO_ROTATION:
            return self._guidance_autorotation(state, dt, altitude)
        else:
            return self._guidance_ground_idle(state, dt)
    
    def _get_target_position(self, state: VTOLStateVector) -> Vector3D:
        if self.current_waypoint < len(self.mission_waypoints):
            return self.mission_waypoints[self.current_waypoint]
        return state.position
    
    def _get_target_velocity(self, state: VTOLStateVector) -> Vector3D:
        if self.current_waypoint < len(self.mission_waypoints):
            target = self.mission_waypoints[self.current_waypoint]
            to_target = target - state.position
            dist = to_target.magnitude()
            if dist > 10:
                return to_target.normalized() * 20.0  # 20 m/s cruise
        return Vector3D()
    
    def _check_waypoint_reached(self, state: VTOLStateVector) -> bool:
        if self.current_waypoint >= len(self.mission_waypoints):
            return False
        target = self.mission_waypoints[self.current_waypoint]
        dist = (target - state.position).magnitude()
        return dist < 50.0  # 50m waypoint capture radius
    
    def _guidance_ground_idle(self, state: VTOLStateVector, dt: float) -> VTOLControlCommand:
        """Ground idle - rotors stopped or at idle RPM"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        return VTOLControlCommand(
            collective=0.0,
            pitch=0.0, roll=0.0, yaw=0.0,
            throttle=0.0,
            rotor_collectives=[0.0]*num_rotors,
            rotor_rpms=[0.0]*num_rotors,
            rotor_tilts=[0.0]*num_rotors,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
    def _guidance_pre_flight(self, state: VTOLStateVector, dt: float) -> VTOLControlCommand:
        """Pre-flight - spin up rotors to hover RPM"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        hover_rpm = 3000
        
        return VTOLControlCommand(
            collective=0.1,
            pitch=0.0, roll=0.0, yaw=0.0,
            throttle=0.3,
            rotor_collectives=[0.1]*num_rotors,
            rotor_rpms=[hover_rpm]*num_rotors,
            rotor_tilts=[0.0]*num_rotors,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
    def _guidance_vertical_takeoff(self, state: VTOLStateVector, dt: float, altitude: float) -> VTOLControlCommand:
        """Vertical takeoff to hover altitude"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        # Altitude control
        alt_error = self.hover_height - altitude
        climb_rate_cmd = max(-self.max_descent_rate, min(self.max_climb_rate, alt_error * 2.0))
        
        # Collective for climb
        collective_base = 0.15  # Hover collective
        collective = collective_base + climb_rate_cmd * 0.02
        
        # Antigravity assist for takeoff
        antigrav = 0.0
        if self.antigravity_available and altitude < 5.0:
            antigrav = self.antigravity_max_level * (1.0 - altitude / 5.0)
            collective *= (1.0 - antigrav)
        
        # Check if reached hover altitude
        if altitude >= self.hover_height - self.hover_tolerance:
            self.set_mode(VTOLFlightMode.HOVER, state.time)
        
        return VTOLControlCommand(
            collective=collective,
            pitch=0.0, roll=0.0, yaw=0.0,
            throttle=collective,
            antigravity_level=antigrav,
            rotor_collectives=[collective]*num_rotors,
            rotor_rpms=[3500]*num_rotors,
            rotor_tilts=[0.0]*num_rotors,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
    def _guidance_hover(self, state: VTOLStateVector, dt: float, altitude: float, target_pos: Vector3D) -> VTOLControlCommand:
        """Hover hold with position control"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        # Position error in world frame
        pos_error = target_pos - state.position
        horizontal_error = Vector3D(pos_error.x, pos_error.y, 0)
        
        # Velocity in body frame
        vel_body = state.to_body_frame(state.velocity)
        
        # Outer loop: position -> velocity
        vel_cmd_x, vel_cmd_y, vel_cmd_z = self.controllers.update_position(
            horizontal_error, -vel_body, dt
        )
        
        # Middle loop: velocity -> attitude
        roll_cmd, pitch_cmd, thrust_cmd = self.controllers.update_velocity(
            Vector3D(vel_cmd_x, vel_cmd_y, vel_cmd_z), vel_body, dt
        )
        
        # Altitude hold
        alt_error = self.hover_height - altitude
        collective = 0.15 + alt_error * 0.05
        
        # Antigravity assist in hover (if available and low battery)
        antigrav = 0.0
        if self.antigravity_available and state.battery_energy / state.max_battery_energy < 0.2:
            antigrav = self.antigravity_max_level * 0.5
            collective *= (1.0 - antigrav)
        
        # Check waypoint
        if self._check_waypoint_reached(state):
            self.current_waypoint += 1
        
        # Distribute collective to rotors with differential for attitude
        rotor_collectives = [collective] * num_rotors
        if num_rotors >= 4:
            # Differential thrust for roll/pitch control
            rotor_collectives[0] += pitch_cmd * 0.1 - roll_cmd * 0.1  # FL
            rotor_collectives[1] += pitch_cmd * 0.1 + roll_cmd * 0.1  # FR
            rotor_collectives[2] -= pitch_cmd * 0.1 - roll_cmd * 0.1  # RL
            rotor_collectives[2] -= pitch_cmd * 0.1 + roll_cmd * 0.1  # RR
        
        return VTOLControlCommand(
            collective=collective,
            pitch=pitch_cmd, roll=roll_cmd, yaw=0.0,
            throttle=collective,
            antigravity_level=antigrav,
            rotor_collectives=rotor_collectives,
            rotor_rpms=[3500]*num_rotors,
            rotor_tilts=[0.0]*num_rotors,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
    def _guidance_hover_taxi(self, state: VTOLStateVector, dt: float, altitude: float,
        target_pos: Vector3D, target_vel: Vector3D) -> VTOLControlCommand:
        """Hover taxi - low-speed translation"""
        # Similar to hover but with velocity tracking
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        vel_body = state.to_body_frame(state.velocity)
        
        # Velocity tracking
        roll_cmd, pitch_cmd, thrust_cmd = self.controllers.update_velocity(
            target_vel, vel_body, dt
        )
        
        # Altitude hold
        alt_error = self.hover_height - altitude
        collective = 0.15 + alt_error * 0.05
        
        # Small tilt for efficiency at speed
        tilt = 0.0
        if target_vel.magnitude() > 5.0:
            tilt = math.radians(10)
        
        rotor_collectives = [collective] * num_rotors
        rotor_tilts = [tilt] * num_rotors
        
        if num_rotors >= 4:
            rotor_collectives[0] += pitch_cmd * 0.1 - roll_cmd * 0.1
            rotor_collectives[1] += pitch_cmd * 0.1 + roll_cmd * 0.1
            rotor_collectives[2] -= pitch_cmd * 0.1 - roll_cmd * 0.1
            rotor_collectives[3] -= pitch_cmd * 0.1 + roll_cmd * 0.1
        
        return VTOLControlCommand(
            collective=collective,
            pitch=pitch_cmd, roll=roll_cmd, yaw=0.0,
            throttle=collective,
            rotor_collectives=rotor_collectives,
            rotor_rpms=[3800]*num_rotors,
            rotor_tilts=rotor_tilts,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
def _guidance_transition_forward(self, state: VTOLStateVector, dt: float,
                altitude: float, horizontal_speed: float) -> VTOLControlCommand:
        """Hover to forward flight transition"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        # Transition progress (0 to 1)
        elapsed = state.time - self.mode_start_time
        progress = min(1.0, elapsed / self.transition_duration)
        self.transition_progress = progress
        
        # Target speed profile
        target_speed = self.transition_start_speed + progress * (self.transition_end_speed - self.transition_start_speed)
        
        # Check if rotors can tilt (heuristic: if transition_end_speed > 2*transition_start_speed)
        rotor_can_tilt = self.transition_end_speed > self.transition_start_speed * 2
        
        # Pitch down to accelerate
        pitch_cmd = -math.radians(15 * progress)
        
        # RPM increases during transition
        rpm = 3500 + progress * 1500
        
        # Collective decreases as wing lifts
        collective = 0.15 - progress * 0.13
        
        # Altitude hold
        alt_error = self.hover_height - altitude
        collective += alt_error * 0.02
        
        # Antigravity assist during transition (helps with lift deficit)
        antigrav = 0.0
        if self.antigravity_available and progress < 0.5:
            antigrav = self.antigravity_max_level * (1.0 - progress * 2)
            collective *= (1.0 - antigrav)
        
        # Tilt rotors forward if they can tilt
        if self.transition_end_speed > self.transition_start_speed * 2:
            target_tilt = progress * math.radians(90)
        else:
            target_tilt = 0.0  # Lift+cruise: rotors stay vertical
        
        # Check transition complete
        if horizontal_speed >= self.transition_end_speed * 0.9 and progress >= 0.9:
            self.set_mode(VTOLFlightMode.FORWARD_FLIGHT, state.time)
        
        rotor_collectives = [collective] * num_rotors
        rotor_tilts = [target_tilt] * num_rotors
        
        return VTOLControlCommand(
            collective=collective,
            pitch=pitch_cmd, roll=0.0, yaw=0.0,
            throttle=collective,
            antigravity_level=antigrav,
            rotor_collectives=[collective] * num_rotors,
            rotor_rpms=[rpm]*num_rotors,
            rotor_tilts=rotor_tilts,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
    def _guidance_forward_flight(self, state: VTOLStateVector, dt: float,
        altitude: float, target_pos: Vector3D, target_vel: Vector3D) -> VTOLControlCommand:
        """Forward flight with aerodynamic control"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        vel_body = state.to_body_frame(state.velocity)
        
        # Velocity tracking
        roll_cmd, pitch_cmd, thrust_cmd = self.controllers.update_velocity(
            target_vel, vel_body, dt
        )
        
        # Altitude hold
        alt_error = self.hover_height - altitude
        pitch_cmd += alt_error * 0.01  # Small pitch for altitude
        
        # Collective for cruise (low, wing provides lift)
        collective = 0.02
        
        # Full forward tilt
        target_tilt = math.radians(90)
        
        rotor_collectives = [collective] * num_rotors
        rotor_tilts = [target_tilt] * num_rotors
        
        return VTOLControlCommand(
            collective=collective,
            pitch=pitch_cmd, roll=roll_cmd, yaw=0.0,
            throttle=collective,
            antigravity_level=0.0,
            rotor_collectives=rotor_collectives,
            rotor_rpms=[5000]*num_rotors,
            rotor_tilts=rotor_tilts,
            flight_mode=self.current_mode,
        timestamp=state.time
        )

    def _guidance_cruise(self, state: VTOLStateVector, dt: float,
                         altitude: float, target_pos: Vector3D, target_vel: Vector3D) -> VTOLControlCommand:
        """Efficient cruise flight"""
        return self._guidance_forward_flight(state, dt, altitude, target_pos, target_vel)
    
    def _guidance_transition_hover(self, state: VTOLStateVector, dt: float,
              altitude: float, horizontal_speed: float) -> VTOLControlCommand:
        """Forward flight to hover transition (deceleration)"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        # Transition progress (1 to 0)
        elapsed = state.time - self.mode_start_time
        progress = max(0.0, 1.0 - elapsed / self.transition_duration)
        self.transition_progress = progress
        
        # Tilt rotors back to vertical
        target_tilt = progress * math.radians(90)
        
        # Pitch up to decelerate
        pitch_cmd = math.radians(15 * (1 - progress))
        
        # RPM decreases
        rpm = 5000 - (1 - progress) * 1500
        
        # Collective increases as wing unloads
        collective = 0.02 + (1 - progress) * 0.13
        
        # Altitude hold
        alt_error = self.hover_height - altitude
        collective += alt_error * 0.02
        
        # Check transition complete
        if horizontal_speed <= self.transition_start_speed * 1.1 and progress <= 0.1:
            self.set_mode(VTOLFlightMode.HOVER, state.time)
        
        rotor_collectives = [collective] * num_rotors
        rotor_tilts = [target_tilt] * num_rotors
        
        return VTOLControlCommand(
            collective=collective,
            pitch=pitch_cmd, roll=0.0, yaw=0.0,
            throttle=collective,
            rotor_collectives=rotor_collectives,
            rotor_rpms=[rpm]*num_rotors,
            rotor_tilts=rotor_tilts,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
    def _guidance_vertical_landing(self, state: VTOLStateVector, dt: float, altitude: float) -> VTOLControlCommand:
        """Vertical landing from hover"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        # Descent rate command
        if altitude > 5.0:
            target_descent = self.descent_rate
        else:
            target_descent = self.final_descent_rate
        
        # Vertical velocity error
        vel_body = state.to_body_frame(state.velocity)
        descent_error = target_descent - vel_body.z
        
        # Collective for controlled descent
        collective = 0.15 + descent_error * 0.05
        
        # Antigravity assist near ground (reduces impact)
        antigrav = 0.0
        if self.antigravity_available and altitude < 3.0:
            antigrav = self.antigravity_max_level * (1.0 - altitude / 3.0)
            collective *= (1.0 - antigrav)
        
        # Check landed
        if altitude <= self.landing_tolerance:
            self.set_mode(VTOLFlightMode.GROUND_IDLE, state.time)
        
        return VTOLControlCommand(
            collective=max(0, collective),
            pitch=0.0, roll=0.0, yaw=0.0,
            throttle=collective,
            antigravity_level=antigrav,
            rotor_collectives=[collective]*num_rotors,
            rotor_rpms=[3200]*num_rotors,
            rotor_tilts=[0.0]*num_rotors,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
    def _guidance_emergency_hover(self, state: VTOLStateVector, dt: float, altitude: float) -> VTOLControlCommand:
        """Emergency hover - maximum stability"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        # Maximum antigravity if available
        antigrav = self.antigravity_max_level if self.antigravity_available else 0.0
        
        collective = 0.18 * (1.0 - antigrav)
        
        return VTOLControlCommand(
            collective=collective,
            pitch=0.0, roll=0.0, yaw=0.0,
            throttle=collective,
            antigravity_level=antigrav,
            rotor_collectives=[collective]*num_rotors,
            rotor_rpms=[4000]*num_rotors,
            rotor_tilts=[0.0]*num_rotors,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
    def _guidance_emergency_land(self, state: VTOLStateVector, dt: float, altitude: float) -> VTOLControlCommand:
        """Emergency landing - maximum descent rate control"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        # Full antigravity for soft landing
        antigrav = self.antigravity_max_level if self.antigravity_available else 0.0
        
        # Very slow descent
        collective = 0.12 * (1.0 - antigrav)
        
        return VTOLControlCommand(
            collective=collective,
            pitch=0.0, roll=0.0, yaw=0.0,
            throttle=collective,
            antigravity_level=antigrav,
            rotor_collectives=[collective]*num_rotors,
            rotor_rpms=[2500]*num_rotors,
            rotor_tilts=[0.0]*num_rotors,
            flight_mode=self.current_mode,
            timestamp=state.time
        )
    
    def _guidance_autorotation(self, state: VTOLStateVector, dt: float, altitude: float) -> VTOLControlCommand:
        """Autorotation for rotor failure (tiltrotor/ducted fan)"""
        num_rotors = len(state.rotor_rpms) if state.rotor_rpms else 4
        
        # In autorotation, rotors freewheel
        # Collective at minimum to maintain rotor RPM
        collective = 0.01
        
        # Tilt slightly forward for forward speed
        target_tilt = math.radians(70)
        
        # Pitch for best glide
        pitch_cmd = -math.radians(5)
        
        return VTOLControlCommand(
            collective=collective,
            pitch=pitch_cmd, roll=0.0, yaw=0.0,
            throttle=0.0,
            rotor_collectives=[collective]*num_rotors,
            rotor_rpms=[0]*num_rotors,  # Freewheeling
            rotor_tilts=[target_tilt]*num_rotors,
            flight_mode=self.current_mode,
            timestamp=state.time
        )


class VTOLMissionPlanner:
    """
    Mission planner for VTOL operations
    Handles vertiport-to-vertiport routing, energy management, and contingency planning
    """
    
    def __init__(self, vehicle_config):
        self.vehicle_config = vehicle_config
        self.vertiports: Dict[str, Dict] = {}
        self.airways: List[Dict] = []
        self.no_fly_zones: List[Dict] = []
        
    def add_vertiport(self, name: str, position: Vector3D, elevation: float = 0,
                      charging: bool = True, max_aircraft: int = 4):
        """Add a vertiport to the network"""
        self.vertiports[name] = {
            'name': name,
            'position': position,
            'elevation': elevation,
            'charging': charging,
            'max_aircraft': max_aircraft,
            'current_occupancy': 0
        }
    
    def add_airway(self, name: str, waypoints: List[Vector3D], 
                   min_altitude: float = 100, max_altitude: float = 500,
                   speed_limit: float = 50.0):
        """Add an airway corridor"""
        self.airways.append({
            'name': name,
            'waypoints': waypoints,
            'min_altitude': min_altitude,
            'max_altitude': max_altitude,
            'speed_limit': speed_limit
        })
    
    def add_no_fly_zone(self, name: str, polygon: List[Vector3D], 
                        min_alt: float = 0, max_alt: float = 10000):
        """Add a no-fly zone"""
        self.no_fly_zones.append({
            'name': name,
            'polygon': polygon,
            'min_alt': min_alt,
            'max_alt': max_alt
        })
    
    def plan_mission(self, origin: str, destination: str,
                     cruise_altitude: float = 300,
                     cruise_speed: float = 40.0) -> List[Vector3D]:
        """Plan a mission between vertiports"""
        if origin not in self.vertiports or destination not in self.vertiports:
            raise ValueError("Vertiport not found")
        
        origin_pos = self.vertiports[origin]['position']
        dest_pos = self.vertiports[destination]['position']
        
        # Simple direct routing (in reality would use airway network)
        waypoints = []
        
        # Departure: climb to cruise altitude
        waypoints.append(Vector3D(origin_pos.x, origin_pos.y, origin_pos.z + 50))  # Initial climb
        waypoints.append(Vector3D(origin_pos.x, origin_pos.y, cruise_altitude))  # Cruise altitude
        
        # Cruise segment (could add intermediate waypoints for airways)
        waypoints.append(Vector3D(dest_pos.x, dest_pos.y, cruise_altitude))
        
        # Arrival: descend to vertiport
        waypoints.append(Vector3D(dest_pos.x, dest_pos.y, dest_pos.z + 50))
        waypoints.append(dest_pos)
        
        return waypoints
    
    def check_energy_feasibility(self, waypoints: List[Vector3D],
            initial_energy: float,
            reserves: float = 0.2) -> Dict:
        """Check if mission is feasible with given energy"""
        total_distance = 0
        for i in range(len(waypoints) - 1):
            total_distance += (waypoints[i+1] - waypoints[i]).magnitude()
        
        # Energy estimate (simplified)
        # Hover/climb/descent: ~200 Wh/km
        # Cruise: ~150 Wh/km
        hover_distance = 1000  # m for takeoff/landing
        cruise_distance = max(0, total_distance - 2 * hover_distance)
        
        energy_hover = hover_distance / 1000 * 200 * 3600  # J
        energy_cruise = cruise_distance / 1000 * 150 * 3600
        total_energy = energy_hover + energy_cruise
        required_energy = total_energy * (1 + reserves)
        
        return {
            'feasible': required_energy <= initial_energy,
            'total_distance_km': total_distance / 1000,
            'estimated_energy_wh': total_energy / 3600,
            'required_energy_wh': required_energy / 3600,
            'available_energy_wh': initial_energy / 3600,
            'margin_percent': (initial_energy - required_energy) / initial_energy * 100
        }
    
    def find_alternate_vertiport(self, current_pos: Vector3D,
            min_energy: float) -> Optional[str]:
        """Find nearest vertiport for diversion"""
        best = None
        best_dist = float('inf')
        
        for name, vertiport in self.vertiports.items():
            dist = (vertiport['position'] - current_pos).magnitude()
            energy_needed = dist / 1000 * 150 * 3600 * 1.3  # 30% margin
            
            if energy_needed <= min_energy and dist < best_dist:
                best = name
                best_dist = dist
        
        return best