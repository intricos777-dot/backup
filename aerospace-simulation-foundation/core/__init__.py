# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Aerospace Simulation Foundation
Core package initialization
"""

# Import from physics first (no dependencies)
from physics.foundations import Vector3D
from physics.foundations import G, c, EARTH_MASS, EARTH_RADIUS, MOON_MASS, MOON_RADIUS

# Import from config (no dependencies on other local modules)
from core.config import (
    CelestialBody,
    RocketConfiguration,
    RocketStage,
    SimulationParams,
    ExoticPropulsionConfig,
    STANDARD_GRAVITY,
    EARTH_RADIUS,
    EARTH_MASS,
    # VTOL/Flying Car configs
    BatteryConfig,
    MotorConfig,
    RotorSpec,
    WingSpec,
    ControlSurfaceSpec,
    VTOLVehicleConfig,
    get_vtol_config,
    list_vtol_configs,
    VTOL_CONFIGS,
    create_joby_s4_config,
    create_lilium_jet_config,
    create_archer_midnight_config,
    create_volocity_config,
    create_alef_model_a_config,
    create_generic_evtol_config
)

# Lazy imports for modules that have circular dependencies
def __getattr__(name):
    """Lazy import to avoid circular dependencies"""
    if name == 'TrajectorySimulator':
        from propulsion.trajectory import TrajectorySimulator
        return TrajectorySimulator
    if name == 'StateVector':
        from propulsion.trajectory import StateVector
        return StateVector
    if name == 'launch_from_earth':
        from propulsion.trajectory import launch_from_earth
        return launch_from_earth
    if name == 'earth_to_moon_transfer':
        from propulsion.trajectory import earth_to_moon_transfer
        return earth_to_moon_transfer
    if name == 'ExoticPropulsionSimulator':
        from propulsion.exotic_physics import ExoticPropulsionSimulator
        return ExoticPropulsionSimulator
    if name == 'AntigravityFieldConfiguration':
        from propulsion.exotic_physics import AntigravityFieldConfiguration
        return AntigravityFieldConfiguration
    if name == 'WarpFieldConfiguration':
        from propulsion.exotic_physics import WarpFieldConfiguration
        return WarpFieldConfiguration
    if name == 'create_antigravity_craft':
        from propulsion.exotic_physics import create_antigravity_craft
        return create_antigravity_craft
    if name == 'get_exotic_propulsion_catalog':
        from propulsion.exotic_physics import get_exotic_propulsion_catalog
        return get_exotic_propulsion_catalog
    if name == 'Orbit':
        from orbits.orbital_mechanics import Orbit
        return Orbit
    if name == 'Maneuver':
        from orbits.orbital_mechanics import Maneuver
        return Maneuver
    if name == 'TransferType':
        from orbits.orbital_mechanics import TransferType
        return TransferType
    if name == 'calculate_hohmann_transfer':
        from orbits.orbital_mechanics import calculate_hohmann_transfer
        return calculate_hohmann_transfer
    if name == 'calculate_lambert_target':
        from orbits.orbital_mechanics import calculate_lambert_target
        return calculate_lambert_target
    if name == 'VTOLTrajectorySimulator':
        from propulsion.trajectory import VTOLTrajectorySimulator
        return VTOLTrajectorySimulator
    if name == 'VTOLStateVector':
        from propulsion.trajectory import VTOLStateVector
        return VTOLStateVector
    if name == 'create_vtol_initial_state':
        from propulsion.trajectory import create_vtol_initial_state
        return create_vtol_initial_state
    if name == 'create_vtol_simulator':
        from propulsion.trajectory import create_vtol_simulator
        return create_vtol_simulator
    if name == 'simulate_vtol_mission':
        from propulsion.trajectory import simulate_vtol_mission
        return simulate_vtol_mission
    if name == 'hover_control_schedule':
        from propulsion.trajectory import hover_control_schedule
        return hover_control_schedule
    if name == 'transition_control_schedule':
        from propulsion.trajectory import transition_control_schedule
        return transition_control_schedule
    if name == 'AerodynamicsModel':
        from physics.aerodynamics import AerodynamicsModel
        return AerodynamicsModel
    if name == 'VehicleAerodynamics':
        from physics.aerodynamics import VehicleAerodynamics
        return VehicleAerodynamics
    if name == 'create_evtol_config':
        from physics.aerodynamics import create_evtol_config
        return create_evtol_config
    if name == 'create_tiltrotor_config':
        from physics.aerodynamics import create_tiltrotor_config
        return create_tiltrotor_config
    if name == 'create_ducted_fan_config':
        from physics.aerodynamics import create_ducted_fan_config
        return create_ducted_fan_config
    if name == 'create_vectored_thrust_config':
        from physics.aerodynamics import create_vectored_thrust_config
        return create_vectored_thrust_config
    if name == 'FlightPhase':
        from physics.aerodynamics import FlightPhase
        return FlightPhase
    if name == 'RotorType':
        from physics.aerodynamics import RotorType
        return RotorType
    if name == 'RotorModel':
        from physics.aerodynamics import RotorModel
        return RotorModel
    if name == 'RotorConfiguration':
        from physics.aerodynamics import RotorConfiguration
        return RotorConfiguration
    if name == 'AerodynamicSurface':
        from physics.aerodynamics import AerodynamicSurface
        return AerodynamicSurface
    if name == 'GuidanceSystem':
        from control.guidance import GuidanceSystem
        return GuidanceSystem
    if name == 'PIDController':
        from control.guidance import PIDController
        return PIDController
    if name == 'ControlCommand':
        from control.guidance import ControlCommand
        return ControlCommand
    if name == 'FlightMode':
        from control.guidance import FlightMode
        return FlightMode
    if name == 'CommandProcessor':
        from control.guidance import CommandProcessor
        return CommandProcessor
    if name == 'VTOLFlightMode':
        from control.guidance import VTOLFlightMode
        return VTOLFlightMode
    if name == 'VTOLControlCommand':
        from control.guidance import VTOLControlCommand
        return VTOLControlCommand
    if name == 'VTOLGuidanceState':
        from control.guidance import VTOLGuidanceState
        return VTOLGuidanceState
    if name == 'VTOLPIDController':
        from control.guidance import VTOLPIDController
        return VTOLPIDController
    if name == 'VTOLGuidanceSystem':
        from control.guidance import VTOLGuidanceSystem
        return VTOLGuidanceSystem
    if name == 'VTOLMissionPlanner':
        from control.guidance import VTOLMissionPlanner
        return VTOLMissionPlanner
    if name == 'AirspaceClass':
        from control.traffic_management import AirspaceClass
        return AirspaceClass
    if name == 'ConflictSeverity':
        from control.traffic_management import ConflictSeverity
        return ConflictSeverity
    if name == 'AvoidanceManeuver':
        from control.traffic_management import AvoidanceManeuver
        return AvoidanceManeuver
    if name == 'AircraftState':
        from control.traffic_management import AircraftState
        return AircraftState
    if name == 'Conflict':
        from control.traffic_management import Conflict
        return Conflict
    if name == 'Corridor':
        from control.traffic_management import Corridor
        return Corridor
    if name == 'Vertiport':
        from control.traffic_management import Vertiport
        return Vertiport
    if name == 'DetectAndAvoid':
        from control.traffic_management import DetectAndAvoid
        return DetectAndAvoid
    if name == 'UrbanAirTrafficManager':
        from control.traffic_management import UrbanAirTrafficManager
        return UrbanAirTrafficManager
    if name == 'GeofenceManager':
        from control.traffic_management import GeofenceManager
        return GeofenceManager
    if name == 'create_urban_utm_demo':
        from control.traffic_management import create_urban_utm_demo
        return create_urban_utm_demo
    if name == 'TrajectoryVisualizer':
        from visualization.viz import TrajectoryVisualizer
        return TrajectoryVisualizer
    if name == 'VisualizationConfig':
        from visualization.viz import VisualizationConfig
        return VisualizationConfig
    if name == 'TrajectoryPoint':
        from visualization.viz import TrajectoryPoint
        return TrajectoryPoint
    if name == 'PlotType':
        from visualization.viz import PlotType
        return PlotType
    if name == 'ExportFormat':
        from visualization.viz import ExportFormat
        return ExportFormat
    if name == 'PerformanceVisualizer':
        from visualization.viz import PerformanceVisualizer
        return PerformanceVisualizer
    if name == 'create_mission_visualization':
        from visualization.viz import create_mission_visualization
        return create_mission_visualization
    if name == 'RotorNoiseModel':
        from visualization.noise_model import RotorNoiseModel
        return RotorNoiseModel
    if name == 'DuctedFanNoiseModel':
        from visualization.noise_model import DuctedFanNoiseModel
        return DuctedFanNoiseModel
    if name == 'JetNoiseModel':
        from visualization.noise_model import JetNoiseModel
        return JetNoiseModel
    if name == 'NoisePropagator':
        from visualization.noise_model import NoisePropagator
        return NoisePropagator
    if name == 'CommunityNoiseAssessment':
        from visualization.noise_model import CommunityNoiseAssessment
        return CommunityNoiseAssessment
    if name == 'NoiseSourceType':
        from visualization.noise_model import NoiseSourceType
        return NoiseSourceType
    if name == 'NoiseMetric':
        from visualization.noise_model import NoiseMetric
        return NoiseMetric
    if name == 'RotorNoiseParams':
        from visualization.noise_model import RotorNoiseParams
        return RotorNoiseParams
    if name == 'AtmosphericConditions':
        from visualization.noise_model import AtmosphericConditions
        return AtmosphericConditions
    if name == 'TerrainProfile':
        from visualization.noise_model import TerrainProfile
        return TerrainProfile
    if name == 'create_vtol_noise_model':
        from visualization.noise_model import create_vtol_noise_model
        return create_vtol_noise_model
    if name == 'predict_mission_noise':
        from visualization.noise_model import predict_mission_noise
        return predict_mission_noise
    if name == 'SchematicGenerator':
        from visualization.schematics import SchematicGenerator
        return SchematicGenerator
    if name == 'DocumentationGenerator':
        from visualization.schematics import DocumentationGenerator
        return DocumentationGenerator
    if name == 'TrajectoryPlotter':
        from visualization.schematics import TrajectoryPlotter
        return TrajectoryPlotter
    if name == 'create_system_schematics':
        from visualization.schematics import create_system_schematics
        return create_system_schematics
    # Spec Export
    if name == 'SpecificationMetadata':
        from visualization.spec_export import SpecificationMetadata
        return SpecificationMetadata
    if name == 'VehicleSpecification':
        from visualization.spec_export import VehicleSpecification
        return VehicleSpecification
    if name == 'MissionSpecification':
        from visualization.spec_export import MissionSpecification
        return MissionSpecification
    if name == 'SimulationResultSpecification':
        from visualization.spec_export import SimulationResultSpecification
        return SimulationResultSpecification
    if name == 'SpecificationExporter':
        from visualization.spec_export import SpecificationExporter
        return SpecificationExporter
    if name == 'SpecificationStandard':
        from visualization.spec_export import SpecificationStandard
        return SpecificationStandard
    if name == 'create_vehicle_spec_from_config':
        from visualization.spec_export import create_vehicle_spec_from_config
        return create_vehicle_spec_from_config
    if name == 'create_mission_spec_from_plan':
        from visualization.spec_export import create_mission_spec_from_plan
        return create_mission_spec_from_plan
    if name == 'create_simulation_spec':
        from visualization.spec_export import create_simulation_spec
        return create_simulation_spec
    if name == 'export_vehicle_config':
        from visualization.spec_export import export_vehicle_config
        return export_vehicle_config
    if name == 'export_mission_plan':
        from visualization.spec_export import export_mission_plan
        return export_mission_plan
    if name == 'export_simulation_results':
        from visualization.spec_export import export_simulation_results
        return export_simulation_results
    if name == 'export_complete_mission_package':
        from visualization.spec_export import export_complete_mission_package
        return export_complete_mission_package
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__version__ = "1.0.0"
__all__ = [
    "Vector3D",
    "G",
    "c",
    "EARTH_MASS",
    "EARTH_RADIUS",
    "MOON_MASS",
    "MOON_RADIUS",
    "STANDARD_GRAVITY",
    "CelestialBody",
    "RocketConfiguration",
    "RocketStage",
    "SimulationParams",
    "ExoticPropulsionConfig",
    # VTOL/Flying Car configs
    "BatteryConfig",
    "MotorConfig",
    "RotorSpec",
    "WingSpec",
    "ControlSurfaceSpec",
    "VTOLVehicleConfig",
    "get_vtol_config",
    "list_vtol_configs",
    "VTOL_CONFIGS",
    "create_joby_s4_config",
    "create_lilium_jet_config",
    "create_archer_midnight_config",
    "create_volocity_config",
    "create_alef_model_a_config",
    "create_generic_evtol_config",
    # Lazy imports - Trajectory
    "TrajectorySimulator",
    "StateVector",
    "launch_from_earth",
    "earth_to_moon_transfer",
    "VTOLTrajectorySimulator",
    "VTOLStateVector",
    "create_vtol_initial_state",
    "create_vtol_simulator",
    "simulate_vtol_mission",
    "hover_control_schedule",
    "transition_control_schedule",
    # Lazy imports - Exotic Physics
    "ExoticPropulsionSimulator",
    "AntigravityFieldConfiguration",
    "WarpFieldConfiguration",
    "create_antigravity_craft",
    "get_exotic_propulsion_catalog",
    # Lazy imports - Orbital Mechanics
    "Orbit",
    "Maneuver",
    "TransferType",
    "calculate_hohmann_transfer",
    "calculate_lambert_target",
    # Lazy imports - Aerodynamics
    "AerodynamicsModel",
    "VehicleAerodynamics",
    "create_evtol_config",
    "create_tiltrotor_config",
    "create_ducted_fan_config",
    "create_vectored_thrust_config",
    "FlightPhase",
    "RotorType",
    "RotorModel",
    "RotorConfiguration",
    "AerodynamicSurface",
    # Control
    "GuidanceSystem",
    "PIDController",
    "ControlCommand",
    "FlightMode",
    "CommandProcessor",
    "VTOLFlightMode",
    "VTOLControlCommand",
    "VTOLGuidanceState",
    "VTOLPIDController",
    "VTOLGuidanceSystem",
    "VTOLMissionPlanner",
    # Traffic Management
    "AirspaceClass",
    "ConflictSeverity",
    "AvoidanceManeuver",
    "AircraftState",
    "Conflict",
    "Corridor",
    "Vertiport",
    "DetectAndAvoid",
    "UrbanAirTrafficManager",
    "GeofenceManager",
    "create_urban_utm_demo",
    # Visualization
    "TrajectoryVisualizer",
    "VisualizationConfig",
    "TrajectoryPoint",
    "PlotType",
    "ExportFormat",
    "PerformanceVisualizer",
    "create_mission_visualization",
    "RotorNoiseModel",
    "DuctedFanNoiseModel",
    "JetNoiseModel",
    "NoisePropagator",
    "CommunityNoiseAssessment",
    "NoiseSourceType",
    "NoiseMetric",
    "RotorNoiseParams",
    "AtmosphericConditions",
    "TerrainProfile",
    "create_vtol_noise_model",
    "predict_mission_noise",
    "SchematicGenerator",
    "DocumentationGenerator",
    "TrajectoryPlotter",
    "create_system_schematics",
    # Spec Export
    "SpecificationMetadata",
    "VehicleSpecification",
    "MissionSpecification",
    "SimulationResultSpecification",
    "SpecificationExporter",
    "SpecificationStandard",
    "create_vehicle_spec_from_config",
    "create_mission_spec_from_plan",
    "create_simulation_spec",
    "export_vehicle_config",
    "export_mission_plan",
    "export_simulation_results",
    "export_complete_mission_package",
]