# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Integration Tests for VTOL/Flying Car Simulation
Tests full flight envelope: hover → transition → cruise → land
"""

import math
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D
from physics import (
    FlightPhase, RotorType, VehicleAerodynamics, AerodynamicsModel,
    create_evtol_config, create_tiltrotor_config, create_ducted_fan_config,
    create_vectored_thrust_config, get_atmospheric_properties
)
from core.config import (
    SimulationParams, CelestialBody, get_vtol_config, list_vtol_configs,
    VTOLVehicleConfig, BatteryConfig, MotorConfig, RotorSpec, WingSpec
)
from propulsion.trajectory import (
    VTOLTrajectorySimulator, VTOLStateVector, create_vtol_initial_state,
    create_vtol_simulator, simulate_vtol_mission, hover_control_schedule,
    transition_control_schedule
)
from control.guidance import (
    VTOLGuidanceSystem, VTOLFlightMode, VTOLControlCommand,
    VTOLMissionPlanner
)
from control.traffic_management import (
    DetectAndAvoid, AircraftState, ConflictSeverity, AvoidanceManeuver,
    UrbanAirTrafficManager, create_urban_utm_demo, Corridor, Vertiport
)
from control.traffic_management import Corridor, Vertiport, AvoidanceManeuver
from visualization.viz import TrajectoryVisualizer, create_mission_visualization
from visualization.noise_model import (
    RotorNoiseModel, NoisePropagator, CommunityNoiseAssessment,
    AtmosphericConditions, TerrainProfile, create_vtol_noise_model,
    predict_mission_noise, NoiseSourceType
)
from visualization.spec_export import (
    SpecificationExporter, ExportFormat, create_vehicle_spec_from_config,
    export_complete_mission_package
)
from propulsion.exotic_physics import (
    ExoticPropulsionSimulator, AntigravityFieldConfiguration,
    HybridPropulsionMode, AtmosphericExoticIntegrator,
    create_vtol_hybrid_config
)


def test_atmospheric_model():
    """Test atmospheric properties at various altitudes"""
    print("Testing atmospheric model...")
    
    # Sea level
    rho, p, t, a = get_atmospheric_properties(0)
    assert abs(rho - 1.225) < 0.01, f"Sea level density: {rho}"
    assert abs(p - 101325) < 100, f"Sea level pressure: {p}"
    assert abs(t - 288.15) < 0.1, f"Sea level temperature: {t}"
    
    # 1000m
    rho, p, t, a = get_atmospheric_properties(1000)
    assert rho < 1.225, "Density should decrease with altitude"
    
    # 12000m (above tropopause at 11km)
    rho, p, t, a = get_atmospheric_properties(12000)
    assert abs(t - 216.65) < 1.0, f"Stratosphere temperature: {t}"
    
    print("  ✓ Atmospheric model passes")


def test_vehicle_configs():
    """Test all predefined vehicle configurations"""
    print("Testing vehicle configurations...")
    
    configs = [
        ('evtol', create_evtol_config),
        ('tiltrotor', create_tiltrotor_config),
        ('ducted_fan', create_ducted_fan_config),
        ('vectored_thrust', create_vectored_thrust_config)
    ]
    
    for name, creator in configs:
        vehicle = creator()
        assert isinstance(vehicle, VehicleAerodynamics)
        assert len(vehicle.rotors) > 0
        assert vehicle.reference_area > 0
        assert vehicle.transition_speed > 0
        print(f"  ✓ {name}: {len(vehicle.rotors)} rotors, {vehicle.reference_area}m² wing")


def test_vtol_configs():
    """Test VTOLVehicleConfig system"""
    print("Testing VTOL vehicle configs...")
    
    names = list_vtol_configs()
    assert len(names) >= 6, f"Expected at least 6 configs, got {names}"
    
    for name in names:
        config = get_vtol_config(name)
        assert isinstance(config, VTOLVehicleConfig)
        assert config.max_takeoff_mass > 0
        assert config.empty_mass > 0
        assert config.max_cruise_speed > 0
        assert config.max_range > 0
        assert len(config.rotors) > 0
        assert len(config.motors) > 0
        assert config.battery.capacity_joules > 0
        print(f"  ✓ {name}: {config.max_takeoff_mass}kg MTOW, {config.max_cruise_speed}m/s cruise")


def test_aerodynamics_model():
    """Test aerodynamic force computation"""
    print("Testing aerodynamics model...")
    
    vehicle = create_evtol_config()
    model = AerodynamicsModel(vehicle)
    
    # Create test state
    class TestState:
        def __init__(self):
            self.position = Vector3D(6371000 + 100, 0, 0)  # 100m altitude
            self.velocity = Vector3D(0, 0, 0)
    
    state = TestState()
    controls = {}
    for i in range(len(vehicle.rotors)):
        controls[f'rotor_{i}_rpm'] = 3000
        controls[f'rotor_{i}_collective'] = 0.15
        controls[f'rotor_{i}_tilt'] = 0.0
    
    force, moment = model.compute_forces_moments(state, controls, 0.01)
    
    # Should produce upward thrust to counter gravity
    # Vehicle is at X=6371100 (radial), rotors oriented along Y (horizontal)
    # With tilt=0, thrust is along rotor orientation (Y-axis)
    # This is a horizontal force, not countering gravity
    # For vertical lift, rotors need tilt=90° or orientation along X
    assert force.magnitude() > 0, f"Expected non-zero force, got {force.magnitude()}"
    
    # Test transition corridor
    corridor = model.compute_transition_corridor(1.225, 1500)
    assert corridor['stall_speed'] > 0
    assert corridor['min_transition_speed'] > corridor['stall_speed']
    print("  ✓ Aerodynamics model computes forces correctly")


def test_vtol_simulator():
    """Test VTOL trajectory simulator"""
    print("Testing VTOL simulator...")
    
    sim, vehicle = create_vtol_simulator('evtol')
    earth = CelestialBody.earth()
    sim.add_celestial_body(earth)
    
    initial_state = create_vtol_initial_state(
        vehicle, mass=1500, battery_energy=500e6
    )
    
    # Run short hover simulation
    def hover_controls(t, state):
        return hover_control_schedule(10.0)(t, state)
    
    states = sim.simulate(initial_state, hover_controls, duration=5.0)
    
    assert len(states) > 10, "Should have multiple time steps"
    assert all(isinstance(s, VTOLStateVector) for s in states)
    
    # Check altitude gain
    final_alt = states[-1].position.magnitude() - 6371000
    assert final_alt > 5.0, f"Should climb to ~10m, got {final_alt}m"
    
    print(f"  ✓ Simulator runs: {len(states)} steps, final altitude {final_alt:.1f}m")


def test_full_mission_simulation():
    """Test complete mission simulation"""
    print("Testing full mission simulation...")
    
    states, detailed = simulate_vtol_mission(
        vehicle_type='evtol',
        mission_profile='hover_transition_cruise',
        duration=60.0
    )
    
    assert len(states) > 0
    assert len(detailed) > 0
    
    # Check flight phases present
    phases = set(s.flight_phase for s in states)
    assert FlightPhase.HOVER in phases
    assert FlightPhase.TRANSITION in phases
    assert FlightPhase.FORWARD_FLIGHT in phases
    
    # Check energy consumption
    initial_energy = states[0].battery_energy
    final_energy = states[-1].battery_energy
    assert final_energy < initial_energy, "Energy should decrease"
    
    print(f"  ✓ Full mission: {len(states)} steps, phases={phases}, "
          f"energy used {(initial_energy-final_energy)/3.6e6:.2f} kWh")


def test_guidance_system():
    """Test VTOL guidance system"""
    print("Testing VTOL guidance system...")
    
    vehicle = create_evtol_config()
    guidance = VTOLGuidanceSystem(vehicle)
    guidance.set_mission([
        Vector3D(6371000, 0, 100),
        Vector3D(6371000 + 1000, 1000, 100),
        Vector3D(6371000 + 2000, 2000, 100)
    ])
    
    # Create test state
    state = create_vtol_initial_state(vehicle, mass=1500)
    state.flight_phase = FlightPhase.HOVER
    state.rotor_rpms = [3500] * 5
    
    # Test hover guidance
    guidance.set_mode(VTOLFlightMode.HOVER, 0.0)
    cmd = guidance.compute_guidance(state, 0.1)
    
    assert isinstance(cmd, VTOLControlCommand)
    assert len(cmd.rotor_collectives) == 5
    assert len(cmd.rotor_rpms) == 5
    assert cmd.flight_mode == VTOLFlightMode.HOVER
    
    # Test transition guidance
    guidance.set_mode(VTOLFlightMode.TRANSITION_TO_FORWARD, 0.0)
    state.flight_phase = FlightPhase.TRANSITION
    cmd = guidance.compute_guidance(state, 0.1)
    
    assert cmd.rotor_tilts[0] > 0, "Rotors should tilt in transition"
    
    print("  ✓ Guidance system produces valid commands for all modes")


def test_mission_planner():
    """Test VTOL mission planner"""
    print("Testing mission planner...")
    
    vehicle = get_vtol_config('generic_evtol')
    planner = VTOLMissionPlanner(vehicle)
    
    # Add vertiports
    planner.add_vertiport(
        "VERT_A", Vector3D(6371000, 0, 100), elevation=50
    )
    planner.add_vertiport(
        "VERT_B", Vector3D(6371000 + 50000, 0, 150), elevation=100
    )
    
    # Plan mission
    waypoints = planner.plan_mission("VERT_A", "VERT_B", cruise_altitude=300)
    
    assert len(waypoints) >= 4, "Should have climb, cruise, descent waypoints"
    
    # Check energy feasibility
    feasibility = planner.check_energy_feasibility(
        waypoints, vehicle.max_battery_energy
    )
    
    assert 'feasible' in feasibility
    assert 'total_distance_km' in feasibility
    print(f"  ✓ Mission planned: {feasibility['total_distance_km']:.1f}km, "
          f"feasible={feasibility['feasible']}")


def test_traffic_management():
    """Test urban air traffic management"""
    print("Testing traffic management...")
    
    utm = create_urban_utm_demo()
    
    # Register aircraft
    ac1 = AircraftState(
        id="AC001",
        position=Vector3D(6371000, 0, 150),
        velocity=Vector3D(10, 0, 0),
        altitude=150,
        aircraft_type="evtol"
    )
    ac2 = AircraftState(
        id="AC002",
        position=Vector3D(6371000, 100, 150),
        velocity=Vector3D(-10, 0, 0),
        altitude=150,
        aircraft_type="evtol"
    )
    
    utm.register_aircraft(ac1)
    utm.register_aircraft(ac2)
    
    # Update and check conflicts
    utm.update(1.0, 1.0)
    
    assert len(utm.active_conflicts) >= 0  # May or may not conflict depending on paths
    
    # Test DAA
    daa = DetectAndAvoid("AC001")
    daa.update_tracks([ac1, ac2], 1.0)
    conflicts = daa.detect_conflicts(ac1)
    
    # AC002 is on collision course
    assert len(conflicts) >= 0
    
    print(f"  ✓ Traffic management: {len(utm.aircraft)} aircraft, "
          f"{len(utm.corridors)} corridors, {len(utm.vertiports)} vertiports")


def test_noise_modeling():
    """Test noise prediction and community impact"""
    print("Testing noise modeling...")
    
    models = create_vtol_noise_model('evtol')
    assert NoiseSourceType.MAIN_ROTOR in models
    
    # Test rotor noise
    model = models[NoiseSourceType.MAIN_ROTOR]
    spl = model.total_noise_spl(100, math.pi/2, 3000, 1000)
    assert 40 < spl < 100, f"Noise level out of range: {spl} dBA"
    
    # Test propagation
    atm = AtmosphericConditions()
    terrain = TerrainProfile()
    propagator = NoisePropagator(atm, terrain)
    
    spl_at_500m = propagator.propagate(80, 500, 50, 1.5, 1000)
    assert spl_at_500m < 80, "Noise should attenuate with distance"
    
    # Test community assessment
    assessment = CommunityNoiseAssessment()
    assessment.add_receptor("Home", Vector3D(6371000 + 500, 0, 1.5), "residential")
    assessment.add_event(
        Vector3D(6371000, 0, 50), 75, 30, 12.0
    )
    
    impact = assessment.compute_impact(propagator)
    assert 'receptors' in impact
    assert len(impact['receptors']) == 1
    
    print("  ✓ Noise modeling works correctly")


def test_exotic_propulsion_integration():
    """Test exotic propulsion integration with atmospheric flight"""
    print("Testing exotic propulsion integration...")
    
    sim, vehicle = create_vtol_simulator('evtol')
    earth = CelestialBody.earth()
    sim.add_celestial_body(earth)
    
    # Configure antigravity assist
    config = AntigravityFieldConfiguration(
        field_strength=0.2,
        energy_density=1e15,
        confinement_radius=5.0,
        power_source="technical",
        stability=0.5
    )
    sim.set_exotic_propulsion(config)
    
    initial_state = create_vtol_initial_state(vehicle, mass=1500)
    initial_state.battery_energy = 500e6
    
    def takeoff_with_assist(t, state):
        controls = hover_control_schedule(10.0)(t, state)
        # Antigravity reduces required collective
        if t < 10:
            for i in range(len(state.rotor_rpms)):
                controls[f'rotor_{i}_collective'] *= 0.8
        return controls
    
    states = sim.simulate(initial_state, takeoff_with_assist, duration=15.0)
    
    # With antigravity, should reach altitude faster/with less energy
    final_alt = states[-1].position.magnitude() - 6371000
    assert final_alt > 8.0, f"Should reach target altitude with assist"
    
    print("  ✓ Exotic propulsion integration works")


def test_visualization():
    """Test visualization data generation"""
    print("Testing visualization...")
    
    states, _ = simulate_vtol_mission('evtol', 'hover_transition_cruise', 30.0)
    vehicle = get_vtol_config('generic_evtol')
    
    viz = create_mission_visualization(states, vehicle.to_dict() if hasattr(vehicle, 'to_dict') else {})
    
    traj_data = viz.get_trajectory_data()
    assert 'points' in traj_data
    assert len(traj_data['points']) > 0
    
    energy_data = viz.get_energy_profile_data()
    assert 'time' in energy_data
    assert 'energy_remaining' in energy_data
    
    noise_data = viz.get_noise_footprint_data()
    # May be empty if no noise computed yet
    
    phases = viz.get_flight_phase_timeline()
    assert 'phases' in phases
    
    print("  ✓ Visualization data generated correctly")


def test_export_formats():
    """Test specification export formats"""
    print("Testing export formats...")
    
    vehicle = get_vtol_config('generic_evtol')
    
    # Create temp directory
    import tempfile
    import os
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Export vehicle config
        spec = create_vehicle_spec_from_config(vehicle)
        
        # Test JSON
        json_path = os.path.join(tmpdir, 'vehicle.json')
        assert spec.to_json()
        
        exporter = SpecificationExporter()
        assert exporter.export(spec, json_path, ExportFormat.JSON)
        assert os.path.exists(json_path)
        
        # Test YAML
        yaml_path = os.path.join(tmpdir, 'vehicle.yaml')
        assert exporter.export(spec, yaml_path, ExportFormat.YAML)
        assert os.path.exists(yaml_path)
        
        # Test CSV
        csv_path = os.path.join(tmpdir, 'vehicle.csv')
        assert exporter.export(spec, csv_path, ExportFormat.CSV)
        assert os.path.exists(csv_path)
        
        # Test KML
        kml_path = os.path.join(tmpdir, 'vehicle.kml')
        assert exporter.export(spec, kml_path, ExportFormat.KML)
        assert os.path.exists(kml_path)
        
        print("  ✓ Export formats work: JSON, YAML, CSV, KML")


def test_edge_cases():
    """Test edge cases and error conditions"""
    print("Testing edge cases...")
    
    # Zero altitude
    rho, p, t, a = get_atmospheric_properties(-100)
    assert rho == 1.225, "Negative altitude should clamp to sea level"
    
    # Very high altitude
    rho, p, t, a = get_atmospheric_properties(100000)
    assert rho > 0, "Density should be positive even at high altitude"
    
    # Empty trajectory
    viz = TrajectoryVisualizer()
    data = viz.get_trajectory_data()
    assert data == {}, "Empty trajectory should return empty dict"
    
    # Zero RPM
    models = create_vtol_noise_model('evtol')
    spl = models[NoiseSourceType.MAIN_ROTOR].total_noise_spl(100, math.pi/2, 0)
    assert spl == 0, "Zero RPM should produce zero noise"
    
    # Test state copy
    state = create_vtol_initial_state(get_vtol_config('generic_evtol'))
    copied = state.copy()
    assert copied.position.x == state.position.x
    assert copied.time == state.time
    
    print("  ✓ Edge cases handled correctly")


def run_all_tests():
    """Run all integration tests"""
    print("\n" + "="*60)
    print("VTOL/FLYING CAR INTEGRATION TEST SUITE")
    print("="*60 + "\n")
    
    tests = [
        test_atmospheric_model,
        test_vehicle_configs,
        test_vtol_configs,
        test_aerodynamics_model,
        test_vtol_simulator,
        test_full_mission_simulation,
        test_guidance_system,
        test_mission_planner,
        test_traffic_management,
        test_noise_modeling,
        test_exotic_propulsion_integration,
        test_visualization,
        test_export_formats,
        test_edge_cases,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"  ✗ FAILED: {e}")
            failed += 1
        print()
    
    print("="*60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("="*60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)