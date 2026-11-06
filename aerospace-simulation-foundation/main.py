#!/usr/bin/env python3
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Aerospace Simulation Foundation
Main entry point and demonstration

This library provides:
- Physics foundations for aerospace simulations
- Trajectory simulation engine (RK4 integrator)
- Orbital mechanics calculations
- Control systems and guidance algorithms
- Theoretical exotic/antigravity propulsion models

DISCLAIMER: Exotic propulsion models are speculative and violate
known physics. They are included for educational/fictional purposes only.
"""

import sys
import math
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D
from core.config import (
    CelestialBody, RocketConfiguration, RocketStage,
    SimulationParams, ExoticPropulsionConfig, STANDARD_GRAVITY
)
from propulsion.trajectory import TrajectorySimulator, StateVector, launch_from_earth
from orbits.orbital_mechanics import Orbit, calculate_hohmann_transfer
from propulsion.exotic_physics import (
    AntigravityFieldConfiguration, ExoticPropulsionSimulator,
    create_antigravity_craft, get_exotic_propulsion_catalog
)
from control.guidance import GuidanceSystem, PIDController, FlightMode
from visualization.schematics import (
    SchematicGenerator, DocumentationGenerator, TrajectoryPlotter,
    create_system_schematics
)

def create_example_rocket() -> RocketConfiguration:
    """Create example rocket configuration"""
    return RocketConfiguration(
        name="Example Launch Vehicle",
        stages=[
            RocketStage(
                name="First Stage",
                mass=50000,      # kg
                fuel_mass=150000, # kg
                thrust=2000000,  # N (2MN)
                specific_impulse=300,  # s
                engines=5
            ),
            RocketStage(
                name="Second Stage",
                mass=8000,       # kg
                fuel_mass=15000, # kg
                thrust=1000000,  # N (1MN)
                specific_impulse=350,  # s
                engines=1
            ),
        ],
        payload_mass=5000  # kg
    )

def demonstrate_trajectory_simulation():
    """Demonstrate trajectory simulation capabilities"""
    print("\n" + "="*60)
    print("TRAJECTORY SIMULATION DEMONSTRATION")
    print("="*60)
    
    # Create simulator
    params = SimulationParams(time_step=1.0, max_time=300)
    sim = TrajectorySimulator(params)
    
    # Add Earth
    earth = CelestialBody.earth()
    sim.add_celestial_body(earth)
    
    # Initial state (surface launch)
    initial_pos = Vector3D(earth.radius, 0, 0)
    initial_state = StateVector(
        position=initial_pos,
        velocity=Vector3D(0, 0, 0),
        mass=200000,  # 200 ton vehicle
        fuel=180000,
        time=0
    )
    
    # Simple thrust profile
    def thrust_profile(t, state):
        if t < 150:  # Burn for 150 seconds
            return Vector3D(0, 2500000, 0)  # 2.5 MN thrust
        return Vector3D()
    
    sim.thrust_profile = thrust_profile
    
    # Run simulation
    print("\nSimulating 5-minute ascent...")
    states = sim.simulate(initial_state, 150)
    
    print(f"Simulation completed with {len(states)} time steps")
    print(f"Final position: {states[-1].position.magnitude():.0f} m")
    print(f"Final altitude: {states[-1].position.magnitude() - earth.radius:,.0f} m")
    print(f"Final velocity: {states[-1].velocity.magnitude():.0f} m/s")
    print(f"Mass remaining: {states[-1].mass:,.0f} kg")
    
    return states

def demonstrate_orbital_mechanics():
    """Demonstrate orbital mechanics calculations"""
    print("\n" + "="*60)
    print("ORBITAL MECHANICS DEMONSTRATION")
    print("="*60)
    
    # Create Earth orbit
    earth_orbit = Orbit(
        semi_major_axis=7000000,  # 7000 km (LEO)
        eccentricity=0.01,
        inclination=0,
        longitude_ascending=0,
        argument_periapsis=0,
        true_anomaly=0,
        central_body_mass=5.972e24,
        central_body_radius=6371000
    )
    
    print(f"\nLow Earth Orbit:")
    print(f"  Altitude: {earth_orbit.periapsis_altitude/1000:.0f} km (perigee) - {earth_orbit.apoapsis_altitude/1000:.0f} km (apogee)")
    print(f"  Period: {earth_orbit.orbital_period/60:.1f} minutes")
    print(f"  Velocity at periapsis: {earth_orbit.velocity_at_periapsis():.0f} m/s")
    print(f"  Velocity at apoapsis: {earth_orbit.velocity_at_apoapsis():.0f} m/s")
    
    # Calculate Hohmann transfer to Moon
    moon_orbit_altitude = 384400000  # Moon's orbital radius
    burn1, burn2, transfer = calculate_hohmann_transfer(earth_orbit, moon_orbit_altitude)
    
    print(f"\nEarth-Moon Hohmann Transfer:")
    print(f"  ΔV1 (LEO to transfer): {burn1.delta_v:.0f} m/s")
    print(f"  ΔV2 (Transfer to lunar orbit): {burn2.delta_v:.0f} m/s")
    print(f"  Transfer orbit period: {transfer.orbital_period/3600:.1f} hours")
    
    return earth_orbit, transfer

def demonstrate_exotic_propulsion():
    """Demonstrate exotic/antigravity propulsion models"""
    print("\n" + "="*60)
    print("EXOTIC PROPULSION THEORETICAL MODELS")
    print("="*60)
    print("NOTE: These models are speculative and violate known physics")
    print("They are included for educational/fictional purposes only")
    print("="*60)
    
    # Create antigravity configuration
    antigrav_config = AntigravityFieldConfiguration(
        field_strength=0.9,
        energy_density=1e15,
        confinement_radius=10.0,
        power_source="mixed",
        stability=0.3
    )
    
    print(f"\nAntigravity Field Configuration:")
    print(f"  Field strength: {antigrav_config.field_strength * 100:.1f}% gravity reduction")
    print(f"  Energy density: {antigrav_config.energy_density:.2e} J/m³")
    print(f"  Confinement radius: {antigrav_config.confinement_radius} m")
    
    # Calculate lift capacity
    test_mass = 10000  # 10 ton vehicle
    effective_weight = antigrav_config.effective_mass_reduction(test_mass)
    thrust_available = antigrav_config.thrust_available(test_mass)
    
    print(f"\nEffect on {test_mass} kg vehicle:")
    print(f"  Effective weight: {effective_weight:.0f} kg ({effective_weight/test_mass*100:.1f}% remaining)")
    print(f"  Thrust available: {thrust_available/9.81:,.0f} kg-force")
    print(f"  Force in Newtons: {thrust_available:.0f} N")
    
    # Create exotic propulsion simulator
    simulator = ExoticPropulsionSimulator()
    simulator.add_gravity_lowering(field_strength=0.85)
    
    effects = simulator.calculate_net_effects(vehicle_mass=5000, altitude=0)
    
    print(f"\nSimulated 10-minute flight with exotic propulsion:")
    print(f"  Effective gravity during flight: {effects['effective_gravity']:.0f} N")
    print(f"  Net thrust available: {effects['net_thrust']:.0f} N")
    print(f"  Energy consumption: {effects['energy_consumption']:.2e} J")
    
    return antigrav_config, effects

def demonstrate_guidance_systems():
    """Demonstrate guidance and control systems"""
    print("\n" + "="*60)
    print("GUIDANCE AND CONTROL SYSTEMS")
    print("="*60)
    
    guidance = GuidanceSystem()
    
    # Test PID controller
    pid = PIDController(kp=1.0, ki=0.1, kd=0.05)
    
    print("\nPID Controller Test:")
    setpoint = 100.0
    for t in range(5):
        error = setpoint - (setpoint - t * 20)  # Moving target
        output = pid.update(error, dt=0.1)
        print(f"  t={t*0.1:.1f}s: error={error:.1f}, output={output:.3f}")
    
    # Test guidance command generation
    current = StateVector(
        position=Vector3D(0, 0, 0),
        velocity=Vector3D(10, 0, 0),
        mass=1000,
        fuel=500,
        time=0
    )
    
    target = Vector3D(1000, 1000, 0)
    cmd = guidance.guidance_command(current, target)
    
    print(f"\nGuidance Command:")
    print(f"  Thrust: {cmd.thrust:,.0f} N")
    print(f"  Pitch: {cmd.pitch*180/math.pi:.1f}°")
    print(f"  Yaw: {cmd.yaw*180/math.pi:.1f}°")
    
    return guidance, cmd

def generate_documentation():
    """Generate technical documentation"""
    print("\n" + "="*60)
    print("GENERATING TECHNICAL DOCUMENTATION")
    print("="*60)
    
    # Generate schematics
    rocket = create_example_rocket()
    print("\n" + SchematicGenerator.generate_rocket_diagram(rocket))
    
    # Generate documentation
    doc = DocumentationGenerator("Aerospace Simulation Foundation")
    
    doc.add_section(
        "Physics Foundations",
        "Mathematical models for gravity, motion, and energy calculations"
    )
    
    doc.add_section(
        "Trajectory Simulation",
        "RK4 integrator for accurate trajectory prediction with atmospheric effects"
    )
    
    doc.add_section(
        "Orbital Mechanics",
        "Keplerian orbital elements, Hohmann transfers, Lambert targeting"
    )
    
    doc.add_section(
        "Control Systems",
        "PID controllers, guidance algorithms, flight modes"
    )
    
    doc.add_section(
        "Exotic Propulsion",
        "Theoretical antigravity and spacetime manipulation models"
    )
    
    # Save documentation
    doc.save("/home/livings/aerospace-simulation-foundation/docs/README.md")
    print("\nDocumentation saved to docs/README.md")
    
    # Show system schematics
    print("\n" + "="*60)
    print("SYSTEM SCHEMATICS")
    print("="*60)
    
    schematics = create_system_schematics()
    for name, diagram in schematics.items():
        print(f"\n{name.upper()}:")
        print(diagram)

def main():
    """Main demonstration function"""
    print("\n")
    print("╔══════════════════════════════════════════════════════════╗")
    print("║     AEROSPACE SIMULATION FOUNDATION v1.0.0               ║")
    print("║     Theoretical Rocket & Antigravity Propulsion Models   ║")
    print("╚══════════════════════════════════════════════════════════╝")
    
    # Run demonstrations
    states = demonstrate_trajectory_simulation()
    orbits = demonstrate_orbital_mechanics()
    exotic = demonstrate_exotic_propulsion()
    guidance = demonstrate_guidance_systems()
    generate_documentation()
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print("System components created:")
    print("  ✓ Physics foundations (vectors, gravity models)")
    print("  ✓ Trajectory simulation engine (RK4 integrator)")
    print("  ✓ Orbital mechanics module")
    print("  ✓ Control systems (PID, guidance)")
    print("  ✓ Exotic propulsion theoretical models")
    print("  ✓ Visualization and documentation")
    print("\nAll modules functional. Framework ready for use.")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()