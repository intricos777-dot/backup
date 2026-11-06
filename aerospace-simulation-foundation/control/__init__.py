# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Control Systems Package
"""

# Lazy imports for control modules
def __getattr__(name):
    """Lazy import to avoid circular dependencies"""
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
    # Traffic Management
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
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__version__ = "1.0.0"
__all__ = [
    "GuidanceSystem",
    "PIDController",
    "ControlCommand",
    "FlightMode",
    "CommandProcessor",
    # VTOL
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
]