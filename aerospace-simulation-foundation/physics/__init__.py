# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Physics Package for Aerospace Simulation Foundation
"""

from physics.foundations import (
    Vector3D,
    GravitationalField,
    ExoticGravityEffect,
    PropulsionType,
    PropulsionSystem,
    G,
    c,
    EARTH_MASS,
    EARTH_RADIUS,
    MOON_MASS,
    MOON_RADIUS
)

from physics.aerodynamics import (
    FlightPhase,
    RotorType,
    AirfoilData,
    RotorConfiguration,
    AerodynamicSurface,
    VehicleAerodynamics,
    RotorModel,
    AerodynamicsModel,
    get_atmospheric_properties,
    dynamic_pressure,
    reynolds_number,
    mach_number,
    lift_coefficient_wing,
    induced_drag_coefficient,
    ground_effect_factor,
    NACA_0012,
    NACA_4412,
    CLARK_Y,
    VR12,
    create_evtol_config,
    create_tiltrotor_config,
    create_ducted_fan_config,
    create_vectored_thrust_config
)

__all__ = [
    # Foundations
    'Vector3D',
    'GravitationalField',
    'ExoticGravityEffect',
    'PropulsionType',
    'PropulsionSystem',
    'G',
    'c',
    'EARTH_MASS',
    'EARTH_RADIUS',
    'MOON_MASS',
    'MOON_RADIUS',
    # Aerodynamics
    'FlightPhase',
    'RotorType',
    'AirfoilData',
    'RotorConfiguration',
    'AerodynamicSurface',
    'VehicleAerodynamics',
    'RotorModel',
    'AerodynamicsModel',
    'get_atmospheric_properties',
    'dynamic_pressure',
    'reynolds_number',
    'mach_number',
    'lift_coefficient_wing',
    'induced_drag_coefficient',
    'ground_effect_factor',
    'NACA_0012',
    'NACA_4412',
    'CLARK_Y',
    'VR12',
    'create_evtol_config',
    'create_tiltrotor_config',
    'create_ducted_fan_config',
    'create_vectored_thrust_config'
]