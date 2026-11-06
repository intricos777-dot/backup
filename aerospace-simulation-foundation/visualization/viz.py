# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Visualization Module for VTOL/Flying Car Simulation
Provides 3D trajectory plotting, energy usage visualization, and noise footprint mapping
"""

import math
import json
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Any
from enum import Enum
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D


class PlotType(Enum):
    """Types of visualization plots"""
    TRAJECTORY_3D = "trajectory_3d"
    TRAJECTORY_2D_TOP = "trajectory_2d_top"
    TRAJECTORY_2D_SIDE = "trajectory_2d_side"
    ENERGY_PROFILE = "energy_profile"
    NOISE_FOOTPRINT = "noise_footprint"
    FLIGHT_PHASE = "flight_phase"
    CONTROL_INPUTS = "control_inputs"
    PERFORMANCE_METRICS = "performance_metrics"
    AIRSPACE_OVERVIEW = "airspace_overview"


class ExportFormat(Enum):
    """Export formats for visualization data"""
    JSON = "json"
    CSV = "csv"
    KML = "kml"  # Google Earth
    GEOJSON = "geojson"
    PLY = "ply"  # 3D point cloud
    OBJ = "obj"  # 3D model
    USD = "usd"  # Universal Scene Description


@dataclass
class TrajectoryPoint:
    """Single point in trajectory with full state"""
    time: float
    position: Vector3D
    velocity: Vector3D
    orientation: Tuple[float, float, float] = (0, 0, 0)  # roll, pitch, yaw
    flight_phase: str = "unknown"
    energy_remaining: float = 0.0
    noise_level: float = 0.0  # dBA at ground
    rotor_rpms: List[float] = field(default_factory=list)
    rotor_tilts: List[float] = field(default_factory=list)
    exotic_field: float = 0.0
    
    def to_dict(self) -> Dict:
        return {
            'time': self.time,
            'position': {'x': self.position.x, 'y': self.position.y, 'z': self.position.z},
            'velocity': {'x': self.velocity.x, 'y': self.velocity.y, 'z': self.velocity.z},
            'speed': self.velocity.magnitude(),
            'orientation': self.orientation,
            'flight_phase': self.flight_phase,
            'energy_remaining': self.energy_remaining,
            'noise_level': self.noise_level,
            'rotor_rpms': self.rotor_rpms,
            'rotor_tilts': self.rotor_tilts,
            'exotic_field': self.exotic_field
        }


@dataclass
class VisualizationConfig:
    """Configuration for visualization"""
    # Plot bounds
    x_range: Tuple[float, float] = (-5000, 5000)
    y_range: Tuple[float, float] = (-5000, 5000)
    z_range: Tuple[float, float] = (0, 2000)
    
    # Appearance
    trajectory_color: str = "viridis"  # colormap
    trajectory_width: float = 2.0
    waypoint_size: float = 10.0
    show_velocity_vectors: bool = True
    velocity_vector_scale: float = 10.0
    show_orientation: bool = True
    
    # Energy plot
    show_battery: bool = True
    show_power: bool = True
    show_regeneration: bool = True
    
    # Noise plot
    noise_colormap: str = "hot"
    noise_contours: List[float] = field(default_factory=lambda: [45, 55, 65, 75])
    
    # Export
    export_format: ExportFormat = ExportFormat.JSON
    include_metadata: bool = True


class TrajectoryVisualizer:
    """
    Main visualization class for VTOL trajectories
    Generates data for 3D plotting, energy profiles, and noise footprints
    """
    
    def __init__(self, config: VisualizationConfig = None):
        self.config = config or VisualizationConfig()
        self.trajectory_points: List[TrajectoryPoint] = []
        self.waypoints: List[Vector3D] = []
        self.corridors: List[Dict] = []
        self.vertiports: List[Dict] = []
        self.noise_grid: List[List[float]] = []
        self.grid_bounds: Tuple[float, float, float, float] = (0, 0, 0, 0)
        
    def add_trajectory_point(self, point: TrajectoryPoint):
        self.trajectory_points.append(point)
    
    def add_trajectory_from_states(self, states: List, vehicle_config: Dict = None):
        """Convert simulation states to trajectory points"""
        for state in states:
            # Handle different state types
            if hasattr(state, 'position') and hasattr(state, 'velocity'):
                pos = state.position
                vel = state.velocity
            else:
                continue
            
            # Extract orientation
            if hasattr(state, 'roll') and hasattr(state, 'pitch') and hasattr(state, 'yaw'):
                orientation = (state.roll, state.pitch, state.yaw)
            else:
                orientation = (0, 0, 0)
            
            # Extract flight phase
            if hasattr(state, 'flight_phase'):
                phase = state.flight_phase.value if hasattr(state.flight_phase, 'value') else str(state.flight_phase)
            else:
                phase = "unknown"
            
            # Extract energy
            if hasattr(state, 'battery_energy'):
                energy = state.battery_energy
            elif hasattr(state, 'fuel'):
                energy = state.fuel * 43e6  # Jet fuel energy density
            else:
                energy = 0.0
            
            # Extract rotor data
            rotor_rpms = getattr(state, 'rotor_rpms', [])
            rotor_tilts = getattr(state, 'rotor_tilts', [])
            
            # Exotic field
            exotic_field = 0.0
            if hasattr(state, 'exotic_field'):
                exotic_field = state.exotic_field
            
            # Estimate noise (simplified)
            noise = self._estimate_noise(rotor_rpms, rotor_tilts, pos.z)
            
            point = TrajectoryPoint(
                time=state.time,
                position=pos,
                velocity=vel,
                orientation=orientation,
                flight_phase=phase,
                energy_remaining=energy,
                noise_level=noise,
                rotor_rpms=rotor_rpms,
                rotor_tilts=rotor_tilts,
                exotic_field=exotic_field
            )
            self.add_trajectory_point(point)
    
    def _estimate_noise(self, rpms: List[float], tilts: List[float], altitude: float) -> float:
        """Estimate ground noise level in dBA"""
        if not rpms:
            return 0.0
        
        # Simplified noise model
        # Noise ~ RPM^2 * blade_count * (1 + tilt_factor)
        total_noise_power = 0.0
        for rpm, tilt in zip(rpms, tilts):
            if rpm > 0:
                tilt_factor = 1.0 + abs(tilt) / (math.pi/2)  # More noise when tilted
                total_noise_power += (rpm / 1000)**2 * tilt_factor
        
        # Convert to dBA at ground (simplified)
        # Reference: 1000 RPM at 100m = 60 dBA
        ref_noise = 60.0
        if total_noise_power > 0:
            noise_at_source = ref_noise + 10 * math.log10(total_noise_power)
        else:
            noise_at_source = 0.0
        
        # Atmospheric attenuation (simplified)
        attenuation = 0.005 * altitude  # dB per meter
        ground_noise = max(0, noise_at_source - attenuation)
        
        return ground_noise
    
    def add_waypoints(self, waypoints: List[Vector3D]):
        self.waypoints = waypoints
    
    def add_corridor(self, name: str, centerline: List[Vector3D], 
                     width: float, min_alt: float, max_alt: float):
        self.corridors.append({
            'name': name,
            'centerline': centerline,
            'width': width,
            'min_alt': min_alt,
            'max_alt': max_alt
        })
    
    def add_vertiport(self, vertiport_data: Dict):
        self.vertiports.append(vertiport_data)
    
    def compute_noise_footprint(self, grid_resolution: float = 50.0,
                                area_bounds: Tuple[float, float, float, float] = None) -> List[List[float]]:
        """Compute noise footprint on ground grid"""
        if area_bounds is None:
            # Auto-compute from trajectory
            if not self.trajectory_points:
                return []
            xs = [p.position.x for p in self.trajectory_points]
            ys = [p.position.y for p in self.trajectory_points]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            margin = 1000.0
            area_bounds = (min_x - margin, max_x + margin, min_y - margin, max_y + margin)
        
        min_x, max_x, min_y, max_y = area_bounds
        nx = int((max_x - min_x) / grid_resolution) + 1
        ny = int((max_y - min_y) / grid_resolution) + 1
        
        noise_grid = [[0.0 for _ in range(nx)] for _ in range(ny)]
        count_grid = [[0 for _ in range(nx)] for _ in range(ny)]
        
        # Accumulate noise from each trajectory point
        for point in self.trajectory_points:
            if point.noise_level <= 0:
                continue
            
            # Project to grid
            gx = int((point.position.x - min_x) / grid_resolution)
            gy = int((point.position.y - min_y) / grid_resolution)
            
            if 0 <= gx < nx and 0 <= gy < ny:
                # Distance-based falloff
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        nx_idx = gx + dx
                        ny_idx = gy + dy
                        if 0 <= nx_idx < nx and 0 <= ny_idx < ny:
                            dist = math.sqrt(dx*dx + dy*dy) * grid_resolution
                            falloff = 1.0 / (1.0 + (dist / 100.0)**2)
                            noise_grid[ny_idx][nx_idx] += point.noise_level * falloff
                            count_grid[ny_idx][nx_idx] += 1
        
        # Average overlapping contributions
        for y in range(ny):
            for x in range(nx):
                if count_grid[y][x] > 0:
                    noise_grid[y][x] /= count_grid[y][x]
        
        self.noise_grid = noise_grid
        self.grid_bounds = area_bounds
        return noise_grid
    
    def get_trajectory_data(self) -> Dict:
        """Get trajectory data for plotting"""
        if not self.trajectory_points:
            return {}
        
        # Separate by flight phase
        phases = {}
        for point in self.trajectory_points:
            phase = point.flight_phase
            if phase not in phases:
                phases[phase] = []
            phases[phase].append(point.to_dict())
        
        return {
            'points': [p.to_dict() for p in self.trajectory_points],
            'by_phase': phases,
            'waypoints': [{'x': w.x, 'y': w.y, 'z': w.z} for w in self.waypoints],
            'corridors': self.corridors,
            'vertiports': self.vertiports,
            'bounds': {
                'x': self.config.x_range,
                'y': self.config.y_range,
                'z': self.config.z_range
            }
        }
    
    def get_energy_profile_data(self) -> Dict:
        """Get energy profile data for plotting"""
        if not self.trajectory_points:
            return {}
        
        times = [p.time for p in self.trajectory_points]
        energies = [p.energy_remaining for p in self.trajectory_points]
        phases = [p.flight_phase for p in self.trajectory_points]
        
        # Compute power (energy rate of change)
        powers = [0.0]
        for i in range(1, len(energies)):
            dt = times[i] - times[i-1]
            if dt > 0:
                power = (energies[i-1] - energies[i]) / dt
            else:
                power = 0.0
            powers.append(power)
        
        return {
            'time': times,
            'energy_remaining': energies,
            'energy_wh': [e / 3600 for e in energies],
            'power_w': powers,
            'power_kw': [p / 1000 for p in powers],
            'flight_phase': phases
        }
    
    def get_noise_footprint_data(self) -> Dict:
        """Get noise footprint data for heatmap plotting"""
        if not self.noise_grid:
            self.compute_noise_footprint()
        
        if not self.noise_grid:
            return {}
        
        min_x, max_x, min_y, max_y = self.grid_bounds
        
        return {
            'grid': self.noise_grid,
            'bounds': {
                'x_min': min_x,
                'x_max': max_x,
                'y_min': min_y,
                'y_max': max_y
            },
            'contours': self.config.noise_contours,
            'colormap': self.config.noise_colormap,
            'max_noise': max(max(row) for row in self.noise_grid) if self.noise_grid else 0
        }
    
    def get_flight_phase_timeline(self) -> Dict:
        """Get flight phase timeline for Gantt-like visualization"""
        if not self.trajectory_points:
            return {}
        
        phases = []
        current_phase = self.trajectory_points[0].flight_phase
        phase_start = self.trajectory_points[0].time
        
        for point in self.trajectory_points[1:]:
            if point.flight_phase != current_phase:
                phases.append({
                    'phase': current_phase,
                    'start_time': phase_start,
                    'end_time': point.time,
                    'duration': point.time - phase_start
                })
                current_phase = point.flight_phase
                phase_start = point.time
        
        # Add final phase
        if self.trajectory_points:
            phases.append({
                'phase': current_phase,
                'start_time': phase_start,
                'end_time': self.trajectory_points[-1].time,
                'duration': self.trajectory_points[-1].time - phase_start
            })
        
        return {
            'phases': phases,
            'total_duration': self.trajectory_points[-1].time if self.trajectory_points else 0
        }
    
    def get_control_inputs_data(self) -> Dict:
        """Get control inputs over time"""
        if not self.trajectory_points:
            return {}
        
        times = [p.time for p in self.trajectory_points]
        
        # Rotor RPMs
        max_rotors = max(len(p.rotor_rpms) for p in self.trajectory_points) if self.trajectory_points else 0
        rotor_rpms = {f'rotor_{i}': [] for i in range(max_rotors)}
        rotor_tilts = {f'rotor_{i}': [] for i in range(max_rotors)}
        
        for point in self.trajectory_points:
            for i, rpm in enumerate(point.rotor_rpms):
                rotor_rpms[f'rotor_{i}'].append(rpm)
            for i, tilt in enumerate(point.rotor_tilts):
                rotor_tilts[f'rotor_{i}'].append(math.degrees(tilt))
        
        # Orientation
        rolls = [math.degrees(p.orientation[0]) for p in self.trajectory_points]
        pitches = [math.degrees(p.orientation[1]) for p in self.trajectory_points]
        yaws = [math.degrees(p.orientation[2]) for p in self.trajectory_points]
        
        return {
            'time': times,
            'rotor_rpms': rotor_rpms,
            'rotor_tilts_deg': rotor_tilts,
            'roll_deg': rolls,
            'pitch_deg': pitches,
            'yaw_deg': yaws,
            'exotic_field': [p.exotic_field for p in self.trajectory_points]
        }
    
    def export(self, filepath: str, format: ExportFormat = None):
        """Export visualization data"""
        fmt = format or self.config.export_format
        
        data = {
            'trajectory': self.get_trajectory_data(),
            'energy': self.get_energy_profile_data(),
            'noise': self.get_noise_footprint_data(),
            'phases': self.get_flight_phase_timeline(),
            'controls': self.get_control_inputs_data()
        }
        
        if fmt == ExportFormat.JSON:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
        elif fmt == ExportFormat.CSV:
            self._export_csv(filepath, data)
        elif fmt == ExportFormat.KML:
            self._export_kml(filepath, data)
        elif fmt == ExportFormat.GEOJSON:
            self._export_geojson(filepath, data)
        elif fmt == ExportFormat.PLY:
            self._export_ply(filepath, data)
        elif fmt == ExportFormat.OBJ:
            self._export_obj(filepath, data)
        elif fmt == ExportFormat.USD:
            self._export_usd(filepath, data)
    
    def _export_csv(self, filepath: str, data: Dict):
        """Export as CSV files (one per dataset)"""
        import csv
        import os
        
        base = os.path.splitext(filepath)[0]
        
        # Trajectory CSV
        with open(f"{base}_trajectory.csv", 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['time', 'x', 'y', 'z', 'vx', 'vy', 'vz', 'speed', 
                           'roll', 'pitch', 'yaw', 'phase', 'energy_j', 'noise_dba'])
            for p in data['trajectory'].get('points', []):
                writer.writerow([
                    p['time'], p['position']['x'], p['position']['y'], p['position']['z'],
                    p['velocity']['x'], p['velocity']['y'], p['velocity']['z'],
                    p['speed'], p['orientation'][0], p['orientation'][1], p['orientation'][2],
                    p['flight_phase'], p['energy_remaining'], p['noise_level']
                ])
        
        # Energy CSV
        with open(f"{base}_energy.csv", 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['time', 'energy_j', 'energy_wh', 'power_w', 'power_kw', 'phase'])
            for t, e, ew, p, pk, ph in zip(
                data['energy'].get('time', []),
                data['energy'].get('energy_remaining', []),
                data['energy'].get('energy_wh', []),
                data['energy'].get('power_w', []),
                data['energy'].get('power_kw', []),
                data['energy'].get('flight_phase', [])
            ):
                writer.writerow([t, e, ew, p, pk, ph])
    
    def _export_kml(self, filepath: str, data: Dict):
        """Export as KML for Google Earth"""
        kml = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<kml xmlns="http://www.opengis.net/kml/2.2">',
               '<Document>',
               '<name>VTOL Trajectory</name>']
        
        # Trajectory path
        kml.append('<Placemark><name>Trajectory</name><LineString><tessellate>1</tessellate><altitudeMode>absolute</altitudeMode><coordinates>')
        for p in data['trajectory'].get('points', []):
            kml.append(f"{p['position']['x']},{p['position']['y']},{p['position']['z']}")
        kml.append('</coordinates></LineString></Placemark>')
        
        # Waypoints
        for i, wp in enumerate(data['trajectory'].get('waypoints', [])):
            kml.append(f'<Placemark><name>WP{i}</name><Point><coordinates>{wp["x"]},{wp["y"]},{wp["z"]}</coordinates></Point></Placemark>')
        
        kml.append('</Document></kml>')
        
        with open(filepath, 'w') as f:
            f.write('\n'.join(kml))
    
    def _export_geojson(self, filepath: str, data: Dict):
        """Export as GeoJSON"""
        features = []
        
        # Trajectory as LineString
        coords = [[p['position']['x'], p['position']['y'], p['position']['z']] 
                  for p in data['trajectory'].get('points', [])]
        features.append({
            'type': 'Feature',
            'properties': {'name': 'trajectory'},
            'geometry': {'type': 'LineString', 'coordinates': coords}
        })
        
        # Waypoints
        for i, wp in enumerate(data['trajectory'].get('waypoints', [])):
            features.append({
                'type': 'Feature',
                'properties': {'name': f'WP{i}'},
                'geometry': {'type': 'Point', 'coordinates': [wp['x'], wp['y'], wp['z']]}
            })
        
        geojson = {
            'type': 'FeatureCollection',
            'features': features
        }
        
        with open(filepath, 'w') as f:
            json.dump(geojson, f, indent=2)
    
    def _export_ply(self, filepath: str, data: Dict):
        """Export trajectory as PLY point cloud"""
        points = data['trajectory'].get('points', [])
        
        with open(filepath, 'w') as f:
            f.write('ply\n')
            f.write('format ascii 1.0\n')
            f.write(f'element vertex {len(points)}\n')
            f.write('property float x\n')
            f.write('property float y\n')
            f.write('property float z\n')
            f.write('property float scalar_noise\n')
            f.write('property float scalar_energy\n')
            f.write('end_header\n')
            
            for p in points:
                f.write(f"{p['position']['x']} {p['position']['y']} {p['position']['z']} {p['noise_level']} {p['energy_remaining']}\n")
    
    def _export_obj(self, filepath: str, data: Dict):
        """Export trajectory as OBJ line"""
        points = data['trajectory'].get('points', [])
        
        with open(filepath, 'w') as f:
            f.write('# VTOL Trajectory\n')
            for p in points:
                f.write(f"v {p['position']['x']} {p['position']['y']} {p['position']['z']}\n")
            
            f.write('l ')
            for i in range(1, len(points) + 1):
                f.write(f'{i} ')
            f.write('\n')
    
    def _export_usd(self, filepath: str, data: Dict):
        """Export as USD (Universal Scene Description) - basic implementation"""
        # USD is complex; this creates a minimal USD file with trajectory as a basis curve
        points = data['trajectory'].get('points', [])
        
        usd = [
            '#usda 1.0',
            'def Xform "VTOLTrajectory" {',
            '    def BasisCurves "Trajectory" {',
            f'        int[] vertexCounts = [{len(points)}]',
            '        point3f[] points = ['
        ]
        
        for p in points:
            usd.append(f'            ({p["position"]["x"]}, {p["position"]["y"]}, {p["position"]["z"]}),')
        
        usd.extend([
            '        ]',
            '        token type = "linear"',
            '        token wrap = "nonPeriodic"',
            '    }',
            '}'
        ])
        
        with open(filepath, 'w') as f:
            f.write('\n'.join(usd))


class PerformanceVisualizer:
    """Visualize performance metrics and comparisons"""
    
    def __init__(self):
        self.metrics: Dict[str, List[float]] = {}
        self.labels: List[str] = []
    
    def add_metric(self, name: str, values: List[float]):
        self.metrics[name] = values
        if name not in self.labels:
            self.labels.append(name)
    
    def get_comparison_data(self) -> Dict:
        """Get data for comparison plots"""
        return {
            'metrics': self.metrics,
            'labels': self.labels,
            'statistics': {
                name: {
                    'mean': sum(v) / len(v) if v else 0,
                    'min': min(v) if v else 0,
                    'max': max(v) if v else 0,
                    'std': math.sqrt(sum((x - sum(v)/len(v))**2 for x in v) / len(v)) if v else 0
                }
                for name, v in self.metrics.items()
            }
        }
    
    def export_comparison(self, filepath: str):
        """Export comparison data as JSON"""
        with open(filepath, 'w') as f:
            json.dump(self.get_comparison_data(), f, indent=2)


def create_mission_visualization(states: List, 
                                 vehicle_config: Dict,
                                 waypoints: List[Vector3D] = None,
                                 corridors: List = None,
                                 vertiports: List = None) -> TrajectoryVisualizer:
    """Convenience function to create full mission visualization"""
    config = VisualizationConfig()
    viz = TrajectoryVisualizer(config)
    viz.add_trajectory_from_states(states, vehicle_config)
    
    if waypoints:
        viz.add_waypoints(waypoints)
    if corridors:
        for c in corridors:
            viz.add_corridor(c.get('name', ''), c.get('centerline', []),
                           c.get('width', 200), c.get('min_alt', 100), c.get('max_alt', 400))
    if vertiports:
        for v in vertiports:
            viz.add_vertiport(v)
    
    # Compute noise footprint
    viz.compute_noise_footprint()
    
    return viz