# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Visualization Package
"""

# Lazy imports for visualization modules
def __getattr__(name):
    """Lazy import to avoid circular dependencies"""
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
    # Viz
    "TrajectoryVisualizer",
    "VisualizationConfig",
    "TrajectoryPoint",
    "PlotType",
    "ExportFormat",
    "PerformanceVisualizer",
    "create_mission_visualization",
    # Noise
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
    # Schematics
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