# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Visualization and Schematic Generation
Creates technical diagrams and documentation for aerospace simulations
"""

import math
from typing import List, Tuple, Optional
from dataclasses import dataclass
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D
from core.config import RocketConfiguration

class SchematicGenerator:
    """Generate technical schematics as diagrams"""
    
    @staticmethod
    def generate_rocket_diagram(config: RocketConfiguration, 
                                filename: str = None) -> str:
        """Generate ASCII rocket schematic"""
        lines = []
        lines.append(f"\n{'='*50}")
        lines.append(f"ROCKET CONFIGURATION: {config.name}")
        lines.append(f"{'='*50}\n")
        
        for i, stage in enumerate(config.stages):
            lines.append(f"STAGE {i+1}: {stage.name}")
            lines.append(f"  Mass: {stage.mass:,.0f} kg")
            lines.append(f"  Fuel: {stage.fuel_mass:,.0f} kg")
            lines.append(f"  Thrust: {stage.thrust:,.0f} N")
            lines.append(f"  Isp: {stage.specific_impulse:,.0f} s")
            lines.append("")
        
        lines.append(f"Payload: {config.payload_mass:,.0f} kg")
        lines.append(f"Total Dry Mass: {config.dry_mass:,.0f} kg")
        lines.append(f"Total Mass: {config.total_mass():,.0f} kg")
        lines.append(f"{'='*50}")
        
        return "\n".join(lines)
    
    @staticmethod
    def generate_orbit_diagram(orbit_data: dict, 
                               filename: str = None) -> str:
        """Generate ASCII orbital diagram"""
        lines = []
        lines.append("\nORBITAL PARAMETERS VISUALIZATION")
        lines.append("-" * 30)
        
        if 'semi_major_axis' in orbit_data:
            a = orbit_data['semi_major_axis']
            e = orbit_data.get('eccentricity', 0)
            
            periapsis = a * (1 - e)
            apoapsis = a * (1 + e)
            
            lines.append(f"Semi-major axis: {a/1000:.1f} km")
            lines.append(f"Periapsis: {periapsis/1000:.1f} km")
            lines.append(f"Apoapsis: {apoapsis/1000:.1f} km")
            lines.append(f"Eccentricity: {e:.4f}")
            lines.append(f"Period: {orbit_data.get('period', 0)/60:.1f} min")
        
        return "\n".join(lines)

@dataclass
class ReportSection:
    title: str
    content: str
    level: int = 1

class DocumentationGenerator:
    """Generate technical documentation"""
    
    def __init__(self, project_name: str):
        self.project_name = project_name
        self.sections: List[ReportSection] = []
    
    def add_section(self, title: str, content: str, level: int = 1):
        self.sections.append(ReportSection(title, content, level))
    
    def generate_markdown(self) -> str:
        lines = [
            f"# {self.project_name}",
            "",
            "## Technical Documentation",
            "",
            "## Table of Contents",
            ""
        ]
        
        # Table of contents
        for i, section in enumerate(self.sections):
            prefix = "#" * section.level
            lines.append(f"{prefix} [{section.title}](#{i})")
        
        lines.append("")
        
        # Content
        for i, section in enumerate(self.sections):
            lines.append(f"## {section.title}")
            lines.append("")
            lines.append(section.content)
            lines.append("")
        
        return "\n".join(lines)
    
    def save(self, filename: str):
        with open(filename, 'w') as f:
            f.write(self.generate_markdown())

# Visualization utilities
class TrajectoryPlotter:
    """Create trajectory visualizations"""
    
    @staticmethod
    def create_path_plot(states: List[StateVector], 
                         bounds: Tuple[float, float] = (-500000, 500000)) -> str:
        """Create simple ASCII path visualization"""
        if not states:
            return "No trajectory data"
        
        # Sample points
        step = max(1, len(states) // 50)
        sampled = states[::step]
        
        min_x = bounds[0]
        max_x = bounds[1]
        width = 60
        
        grid = [[' ' for _ in range(width)] for _ in range(20)]
        
        for state in sampled:
            x = state.position.x
            y = state.position.y / 2  # Scale for display
            
            col = int((x - min_x) / (max_x - min_x) * (width - 1))
            row = int((y + 100000) / 200000 * 19)
            
            col = max(0, min(width - 1, col))
            row = max(0, min(19, row))
            
            grid[19 - row][col] = '*'
        
        lines = ["\nTrajectory Plot:"]
        for row in grid:
            lines.append("|" + "".join(row) + "|")
        lines.append("+" + "-" * width + "+")
        
        return "\n".join(lines)

def create_system_schematics() -> dict:
    """Create complete system schematics"""
    
    schematics = {
        "rocket_architecture": """
┌─────────────────────────────────────────────┐
│          PROPULSION SYSTEM LAYERS          │
├─────────────────────────────────────────────┤
│  Stage 3: Payload Fairing + Avionics        │
│  ─────────────────────────────────────     │
│  Stage 2: Second Stage Engine               │
│  ────────────────────────────               │
│  Stage 1: First Stage Engines               │
│  ─────────────────────────────────────     │
│  Boosters: SRBs/Lower Stage Engines         │
└─────────────────────────────────────────────┘
        """,
        "guidance_system": """
┌─────────────────────────────────────────────┐
│              GUIDANCE ARCHITECTURE         │
├─────────────────────────────────────────────┤
│  Flight Computer ─→ Guidance Algorithm      │
│        ↓                                   │
│  Navigation Sensors (GPS, IMU, Star Tracker)│
│        ↓                                   │
│  Actuator Control (RCS, Gimbal, Throttle)   │
└─────────────────────────────────────────────┘
        """,
        "control_loop": """
Time: t ───────────────────────────────────────→ t+dt
  │           │               │               │
  ▼           ▼               ▼               ▼
┌──────────────────┐     ┌──────────────────┐
│ Measure State    │     │ Guidance Command │
│ (pos, vel, etc.) │────▶│ (thrust, pitch)  │
└──────────────────┘     └──────────────────┘
           │                        │
           ▼                        ▼
      ┌───────────────────────────────┐
      │       ACTUATOR INTERFACE      │
      │   Thrust Vectoring, Control     │
      └───────────────────────────────┘
                     ↓
                ┌──────────┐
                │  Nozzle  │
                │   or     │
                │Exotic FX │
                └──────────┘
        """,
        "exotic_propulsion": """
┌─────────────────────────────────────────────┐
│         EXOTIC PROPULSION SYSTEM           │
├─────────────────────────────────────────────┤
│  Gravity Coupling Array                    │
│  ─────────────────────────────────────     │
│  Spacetime Metric Manipulator               │
│  ────────────────────────────               │
│  E.M. Drive Resonator                       │
│  ────────────────────────────               │
│  Casimir Plate Assemblies                   │
└─────────────────────────────────────────────┘
Warning: Theoretical model only!
        """
    }
    
    return schematics