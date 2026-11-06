# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Specification Sheets & Export Formats
Provides standardized export for VTOL vehicle configurations, missions, and simulation results
"""

import json
import yaml
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional, Union
from enum import Enum
from pathlib import Path
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D


class ExportFormat(Enum):
    """Supported export formats"""
    JSON = "json"
    YAML = "yaml"
    USD = "usd"  # Universal Scene Description
    XML = "xml"
    CSV = "csv"
    KML = "kml"
    GEOJSON = "geojson"
    PLY = "ply"
    OBJ = "obj"
    STEP = "step"  # ISO 10303 STEP
    GLTF = "gltf"  # GL Transmission Format


class SpecificationStandard(Enum):
    """Specification standards for compliance"""
    EASA_SC_VTOL = "easa_sc_vtol"
    FAA_PART23 = "faa_part23"
    FAA_PART21_17 = "faa_part21_17"
    ASTM_F3269 = "astm_f3269"  # VTOL certification
    ICAO_ANNEX16 = "icao_annex16"  # Noise certification
    SAE_AS681 = "sae_as681"  # VTOL performance
    ISO_10303 = "iso_10303"  # STEP


@dataclass
class SpecificationMetadata:
    """Metadata for specification documents"""
    title: str
    version: str = "1.0"
    author: str = ""
    organization: str = ""
    date: str = ""
    classification: str = "UNCLASSIFIED"
    standard: SpecificationStandard = SpecificationStandard.EASA_SC_VTOL
    description: str = ""
    keywords: List[str] = field(default_factory=list)
    revision_history: List[Dict[str, str]] = field(default_factory=list)


@dataclass
class VehicleSpecification:
    """Complete vehicle specification for export"""
    metadata: SpecificationMetadata
    
    # Identification
    designation: str = ""
    manufacturer: str = ""
    model: str = ""
    category: str = "eVTOL"
    
    # General arrangement
    length: float = 0.0  # m
    width: float = 0.0  # m
    height: float = 0.0  # m
    wingspan: float = 0.0  # m
    rotor_diameter: float = 0.0  # m
    
    # Mass properties
    max_takeoff_mass: float = 0.0  # kg
    empty_mass: float = 0.0  # kg
    payload_mass: float = 0.0  # kg
    fuel_mass: float = 0.0  # kg
    battery_mass: float = 0.0  # kg
    cg_limits: Dict[str, float] = field(default_factory=dict)
    
    # Performance
    max_cruise_speed: float = 0.0  # m/s
    max_range: float = 0.0  # m
    max_endurance: float = 0.0  # s
    hover_ceiling: float = 0.0  # m
    service_ceiling: float = 0.0  # m
    rate_of_climb: float = 0.0  # m/s
    rate_of_descent: float = 0.0  # m/s
    takeoff_distance: float = 0.0  # m
    landing_distance: float = 0.0  # m
    
    # Propulsion
    propulsion_type: str = "electric"
    num_rotors: int = 0
    num_engines: int = 0
    total_power: float = 0.0  # kW
    rotor_disk_loading: float = 0.0  # N/m²
    power_loading: float = 0.0  # W/N
    
    # Aerodynamics
    wing_area: float = 0.0  # m²
    aspect_ratio: float = 0.0
    lift_curve_slope: float = 0.0
    max_lift_coefficient: float = 0.0
    drag_coefficient: float = 0.0
    
    # Avionics & Systems
    flight_control_system: str = ""
    navigation_system: str = ""
    communication_system: str = ""
    detect_avoid_system: str = ""
    
    # Noise
    noise_hover_sepl: float = 0.0  # dBA at 50m
    noise_flyover_sepl: float = 0.0  # dBA at 150m
    noise_certification_basis: str = ""
    
    # Certification
    certification_basis: str = ""
    design_assurance_level: str = ""
    type_certificate: str = ""
    
    # Operational
    crew: int = 1
    passengers: int = 0
    cargo_volume: float = 0.0  # m³
    operating_environment: str = "urban"
    weather_limits: Dict[str, float] = field(default_factory=dict)
    
    # Maintenance
    mtbf: float = 0.0  # hours
    inspection_intervals: Dict[str, float] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)
    
    def to_yaml(self) -> str:
        return yaml.dump(self.to_dict(), default_flow_style=False)


@dataclass
class MissionSpecification:
    """Mission specification for export"""
    metadata: SpecificationMetadata
    
    # Mission identification
    mission_id: str = ""
    mission_type: str = "transport"  # transport, survey, emergency, training
    priority: str = "normal"  # low, normal, high, emergency
    
    # Route
    origin: Dict[str, float] = field(default_factory=dict)  # lat, lon, alt
    destination: Dict[str, float] = field(default_factory=dict)
    waypoints: List[Dict[str, float]] = field(default_factory=list)
    alternate_vertiports: List[Dict] = field(default_factory=list)
    
    # Airspace
    corridors_used: List[str] = field(default_factory=list)
    airspace_classes: List[str] = field(default_factory=list)
    
    # Timing
    departure_time: float = 0.0  # Unix timestamp
    estimated_arrival: float = 0.0
    max_flight_time: float = 0.0  # seconds
    
    # Performance requirements
    required_range: float = 0.0
    required_payload: float = 0.0
    required_speed: float = 0.0
    
    # Energy
    energy_budget: float = 0.0  # J
    reserve_energy: float = 0.0  # J
    charging_plan: List[Dict] = field(default_factory=list)
    
    # Constraints
    noise_constraints: Dict[str, float] = field(default_factory=dict)
    weather_minima: Dict[str, float] = field(default_factory=dict)
    airspace_restrictions: List[Dict] = field(default_factory=list)
    
    # Contingency
    divert_criteria: Dict[str, float] = field(default_factory=dict)
    emergency_procedures: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)
    
    def to_yaml(self) -> str:
        return yaml.dump(self.to_dict(), default_flow_style=False)


@dataclass
class SimulationResultSpecification:
    """Simulation results specification for export"""
    metadata: SpecificationMetadata
    
    # Simulation info
    simulation_id: str = ""
    simulator_version: str = ""
    vehicle_config: str = ""  # Reference to vehicle spec
    mission_config: str = ""  # Reference to mission spec
    
    # Initial conditions
    initial_state: Dict[str, Any] = field(default_factory=dict)
    atmospheric_conditions: Dict[str, float] = field(default_factory=dict)
    
    # Results summary
    success: bool = True
    flight_time: float = 0.0  # s
    distance_flown: float = 0.0  # m
    energy_consumed: float = 0.0  # J
    final_energy: float = 0.0  # J
    energy_margin: float = 0.0  # %
    
    # Trajectory
    trajectory_points: int = 0
    max_altitude: float = 0.0
    max_speed: float = 0.0
    max_load_factor: float = 0.0
    
    # Flight phases
    phase_durations: Dict[str, float] = field(default_factory=dict)
    phase_energy: Dict[str, float] = field(default_factory=dict)
    
    # Performance metrics
    takeoff_performance: Dict[str, float] = field(default_factory=dict)
    hover_performance: Dict[str, float] = field(default_factory=dict)
    transition_performance: Dict[str, float] = field(default_factory=dict)
    cruise_performance: Dict[str, float] = field(default_factory=dict)
    landing_performance: Dict[str, float] = field(default_factory=dict)
    
    # Noise
    noise_footprint: Dict[str, Any] = field(default_factory=dict)
    community_impact: Dict[str, Any] = field(default_factory=dict)
    
    # Safety
    conflicts_detected: int = 0
    conflicts_resolved: int = 0
    min_separation: float = 0.0
    max_bank_angle: float = 0.0
    max_pitch_angle: float = 0.0
    
    # Exotic propulsion
    exotic_energy_used: float = 0.0
    antigravity_assist_time: float = 0.0
    
    # Validation
    convergence_achieved: bool = True
    numerical_errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)
    
    def to_yaml(self) -> str:
        return yaml.dump(self.to_dict(), default_flow_style=False)


class SpecificationExporter:
    """
    Exports specifications and simulation results in multiple formats
    """
    
    def __init__(self):
        self.export_handlers = {
            ExportFormat.JSON: self._export_json,
            ExportFormat.YAML: self._export_yaml,
            ExportFormat.USD: self._export_usd,
            ExportFormat.XML: self._export_xml,
            ExportFormat.CSV: self._export_csv,
            ExportFormat.KML: self._export_kml,
            ExportFormat.GEOJSON: self._export_geojson,
            ExportFormat.PLY: self._export_ply,
            ExportFormat.OBJ: self._export_obj,
            ExportFormat.STEP: self._export_step,
            ExportFormat.GLTF: self._export_gltf,
        }
    
    def export(self, obj: Any, filepath: str, format: ExportFormat = None,
               metadata: SpecificationMetadata = None) -> bool:
        """Export object to file"""
        fmt = format or ExportFormat.JSON
        if fmt not in self.export_handlers:
            raise ValueError(f"Unsupported export format: {fmt}")
        
        # Add metadata if provided
        if metadata and hasattr(obj, 'metadata'):
            obj.metadata = metadata
        
        try:
            handler = self.export_handlers[fmt]
            handler(obj, filepath)
            return True
        except Exception as e:
            print(f"Export failed: {e}")
            return False
    
    def _export_json(self, obj: Any, filepath: str):
        with open(filepath, 'w') as f:
            if hasattr(obj, 'to_json'):
                f.write(obj.to_json())
            else:
                json.dump(obj, f, indent=2, default=str)
    
    def _export_yaml(self, obj: Any, filepath: str):
        with open(filepath, 'w') as f:
            if hasattr(obj, 'to_yaml'):
                f.write(obj.to_yaml())
            else:
                yaml.dump(obj, f, default_flow_style=False)
    
    def _export_usd(self, obj: Any, filepath: str):
        """Export as USD (Universal Scene Description)"""
        # USD is complex - this creates a basic structure
        if hasattr(obj, 'to_dict'):
            data = obj.to_dict()
        else:
            data = obj
        
        usd_content = self._generate_usd(data)
        with open(filepath, 'w') as f:
            f.write(usd_content)
    
    def _generate_usd(self, data: Dict) -> str:
        """Generate basic USD file"""
        lines = [
            '#usda 1.0',
            'def Xform "VTOLSpecification" {'
        ]
        
        def dict_to_usd(d: Dict, indent: int = 1):
            for key, value in d.items():
                prefix = '    ' * indent
                if isinstance(value, dict):
                    lines.append(f'{prefix}def Xform "{key}" {{')
                    dict_to_usd(value, indent + 1)
                    lines.append(f'{prefix}}}')
                elif isinstance(value, list):
                    lines.append(f'{prefix}# Array: {key} ({len(value)} items)')
                    for i, item in enumerate(value):
                        if isinstance(item, dict):
                            lines.append(f'{prefix}def Xform "{key}_{i}" {{')
                            dict_to_usd(item, indent + 1)
                            lines.append(f'{prefix}}}')
                        else:
                            lines.append(f'{prefix}# {key}[{i}] = {item}')
                else:
                    lines.append(f'{prefix}# {key} = {value}')
        
        dict_to_usd(data)
        lines.append('}')
        return '\n'.join(lines)
    
    def _export_xml(self, obj: Any, filepath: str):
        """Export as XML"""
        import xml.etree.ElementTree as ET
        
        if hasattr(obj, 'to_dict'):
            data = obj.to_dict()
        else:
            data = obj
        
        root = ET.Element('VTOLSpecification')
        self._dict_to_xml(root, data)
        
        tree = ET.ElementTree(root)
        tree.write(filepath, encoding='utf-8', xml_declaration=True)
    
    def _dict_to_xml(self, parent: Any, data: Dict):
        """Convert dict to XML elements"""
        import xml.etree.ElementTree as ET
        
        for key, value in data.items():
            if isinstance(value, dict):
                child = ET.SubElement(parent, key)
                self._dict_to_xml(child, value)
            elif isinstance(value, list):
                child = ET.SubElement(parent, key)
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        item_elem = ET.SubElement(child, f'item_{i}')
                        self._dict_to_xml(item_elem, item)
                    else:
                        item_elem = ET.SubElement(child, 'item')
                        item_elem.text = str(item)
            else:
                child = ET.SubElement(parent, key)
                child.text = str(value)
    
    def _export_csv(self, obj: Any, filepath: str):
        """Export as CSV (flattened)"""
        import csv
        
        if hasattr(obj, 'to_dict'):
            data = obj.to_dict()
        else:
            data = obj
        
        # Flatten nested dict
        flat = self._flatten_dict(data)
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Parameter', 'Value'])
            for k, v in flat.items():
                writer.writerow([k, v])
    
    def _flatten_dict(self, d: Dict, parent_key: str = '', sep: str = '.') -> Dict:
        """Flatten nested dictionary"""
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key, sep=sep).items())
            elif isinstance(v, list):
                for i, item in enumerate(v):
                    if isinstance(item, dict):
                        items.extend(self._flatten_dict(item, f"{new_key}[{i}]", sep=sep).items())
                    else:
                        items.append((f"{new_key}[{i}]", item))
            else:
                items.append((new_key, v))
        return dict(items)
    
    def _export_kml(self, obj: Any, filepath: str):
        """Export as KML for Google Earth"""
        if hasattr(obj, 'to_dict'):
            data = obj.to_dict()
        else:
            data = obj
        
        # Extract trajectory if present
        kml = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<kml xmlns="http://www.opengis.net/kml/2.2">',
               '<Document>']
        
        # Try to find trajectory data
        traj = data.get('trajectory', {}).get('points', [])
        if traj:
            kml.append('<Placemark><name>Trajectory</name><LineString><tessellate>1</tessellate><altitudeMode>absolute</altitudeMode><coordinates>')
            for p in traj:
                pos = p.get('position', {})
                kml.append(f"{pos.get('x',0)},{pos.get('y',0)},{pos.get('z',0)}")
            kml.append('</coordinates></LineString></Placemark>')
        
        # Waypoints
        wps = data.get('trajectory', {}).get('waypoints', [])
        for i, wp in enumerate(wps):
            kml.append(f'<Placemark><name>WP{i}</name><Point><coordinates>{wp.get("x",0)},{wp.get("y",0)},{wp.get("z",0)}</coordinates></Point></Placemark>')
        
        kml.append('</Document></kml>')
        
        with open(filepath, 'w') as f:
            f.write('\n'.join(kml))
    
    def _export_geojson(self, obj: Any, filepath: str):
        """Export as GeoJSON"""
        if hasattr(obj, 'to_dict'):
            data = obj.to_dict()
        else:
            data = obj
        
        features = []
        
        # Trajectory
        traj = data.get('trajectory', {}).get('points', [])
        if traj:
            coords = [[p.get('position',{}).get('x',0), p.get('position',{}).get('y',0), p.get('position',{}).get('z',0)] for p in traj]
            features.append({
                'type': 'Feature',
                'properties': {'name': 'trajectory'},
                'geometry': {'type': 'LineString', 'coordinates': coords}
            })
        
        geojson = {'type': 'FeatureCollection', 'features': features}
        
        with open(filepath, 'w') as f:
            json.dump(geojson, f, indent=2)
    
    def _export_ply(self, obj: Any, filepath: str):
        """Export as PLY point cloud"""
        if hasattr(obj, 'to_dict'):
            data = obj.to_dict()
        else:
            data = obj
        
        traj = data.get('trajectory', {}).get('points', [])
        
        with open(filepath, 'w') as f:
            f.write('ply\n')
            f.write('format ascii 1.0\n')
            f.write(f'element vertex {len(traj)}\n')
            f.write('property float x\n')
            f.write('property float y\n')
            f.write('property float z\n')
            f.write('property float noise\n')
            f.write('property float energy\n')
            f.write('end_header\n')
            
            for p in traj:
                pos = p.get('position', {})
                f.write(f"{pos.get('x',0)} {pos.get('y',0)} {pos.get('z',0)} {p.get('noise_level',0)} {p.get('energy_remaining',0)}\n")
    
    def _export_obj(self, obj: Any, filepath: str):
        """Export as OBJ"""
        if hasattr(obj, 'to_dict'):
            data = obj.to_dict()
        else:
            data = obj
        
        traj = data.get('trajectory', {}).get('points', [])
        
        with open(filepath, 'w') as f:
            f.write('# VTOL Trajectory\n')
            for p in traj:
                pos = p.get('position', {})
                f.write(f"v {pos.get('x',0)} {pos.get('y',0)} {pos.get('z',0)}\n")
            
            f.write('l ')
            for i in range(1, len(traj) + 1):
                f.write(f'{i} ')
            f.write('\n')
    
    def _export_step(self, obj: Any, filepath: str):
        """Export as STEP (ISO 10303) - placeholder for CAD integration"""
        # STEP export is complex - this creates a minimal structure
        step = [
            'ISO-10303-21;',
            'HEADER;',
            "FILE_DESCRIPTION(('VTOL Specification'),'2;1');",
            "FILE_NAME('VTOL_Specification','','','',','',');",
            "FILE_SCHEMA(('CONFIG_CONTROL_DESIGN'));",
            'ENDSEC;',
            'DATA;',
            "#1=APPLICATION_CONTEXT('CORE');",
            "#2=APPLICATION_PROTOCOL_DEFINITION('VTOL',#1);",
            'ENDSEC;',
            'END-ISO-10303-21;'
        ]
        
        with open(filepath, 'w') as f:
            f.write('\n'.join(step))
    
    def _export_gltf(self, obj: Any, filepath: str):
        """Export as glTF - placeholder for 3D web"""
        # glTF is JSON-based 3D format
        gltf = {
            "asset": {"version": "2.0", "generator": "Aerospace Simulation Foundation"},
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0}],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
            "accessors": [],
            "bufferViews": [],
            "buffers": []
        }
        
        with open(filepath, 'w') as f:
            json.dump(gltf, f, indent=2)


def create_vehicle_spec_from_config(config) -> VehicleSpecification:
    """Create vehicle specification from VTOLVehicleConfig"""
    from core.config import VTOLVehicleConfig
    
    if not isinstance(config, VTOLVehicleConfig):
        raise ValueError("Expected VTOLVehicleConfig")
    
    metadata = SpecificationMetadata(
        title=f"{config.name} Vehicle Specification",
        version="1.0",
        manufacturer=config.manufacturer,
        standard=SpecificationStandard.EASA_SC_VTOL
    )
    
    # Compute derived values
    total_power_kw = sum(m.max_power for m in config.motors) / 1000
    total_disk_area = sum(r.disk_area * r.count for r in config.rotors)
    disk_loading = config.max_takeoff_mass * 9.81 / total_disk_area if total_disk_area > 0 else 0
    power_loading = sum(m.max_power for m in config.motors) / (config.max_takeoff_mass * 9.81) if config.max_takeoff_mass > 0 else 0
    
    spec = VehicleSpecification(
        metadata=metadata,
        designation=config.name,
        manufacturer=config.manufacturer,
        model=config.name,
        category=config.category,
        
        length=config.reference_chord * 3,
        width=config.reference_span,
        height=2.0,
        wingspan=config.reference_span,
        rotor_diameter=max((r.diameter for r in config.rotors), default=0),
        
        max_takeoff_mass=config.max_takeoff_mass,
        empty_mass=config.empty_mass,
        payload_mass=config.payload_mass,
        battery_mass=config.battery_mass,
        
        max_cruise_speed=config.max_cruise_speed,
        max_range=config.max_range,
        max_endurance=config.max_endurance,
        hover_ceiling=config.hover_ceiling,
        service_ceiling=config.hover_ceiling * 1.5,
        rate_of_climb=config.max_climb_rate,
        rate_of_descent=config.max_descent_rate,
        
        propulsion_type="electric",
        num_rotors=sum(r.count for r in config.rotors),
        total_power=total_power_kw,
        rotor_disk_loading=disk_loading,
        power_loading=power_loading,
        
        wing_area=config.wing.area,
        aspect_ratio=config.wing.aspect_ratio,
        
        noise_hover_sepl=config.noise_hover_sepl,
        noise_flyover_sepl=config.noise_cruise_sepl,
        
        certification_basis=config.certification_category,
        design_assurance_level=config.design_assurance_level,
        
        crew=1,
        passengers=int(config.payload_mass / 80),
        
        weather_limits={
            'max_wind': 15.0,
            'max_gust': 20.0,
            'min_visibility': 3000,
            'max_precipitation': 2.5
        }
    )
    
    return spec


def create_mission_spec_from_plan(plan: Dict, vehicle_config) -> MissionSpecification:
    """Create mission specification from flight plan"""
    metadata = SpecificationMetadata(
        title=f"Mission {plan.get('mission_id', 'Untitled')}",
        standard=SpecificationStandard.EASA_SC_VTOL
    )
    
    spec = MissionSpecification(
        metadata=metadata,
        mission_id=plan.get('mission_id', ''),
        mission_type=plan.get('mission_type', 'transport'),
        priority=plan.get('priority', 'normal'),
        
        origin=plan.get('origin', {}),
        destination=plan.get('destination', {}),
        waypoints=plan.get('waypoints', []),
        
        departure_time=plan.get('departure_time', 0),
        estimated_arrival=plan.get('estimated_arrival', 0),
        max_flight_time=plan.get('max_flight_time', 0),
        
        required_range=plan.get('required_range', 0),
        required_payload=plan.get('required_payload', 0),
        
        energy_budget=plan.get('energy_budget', vehicle_config.max_battery_energy),
        reserve_energy=plan.get('reserve_energy', vehicle_config.max_battery_energy * 0.2)
    )
    
    return spec


def create_simulation_spec(results: Dict, vehicle_config, mission_plan: Dict) -> SimulationResultSpecification:
    """Create simulation result specification"""
    metadata = SpecificationMetadata(
        title=f"Simulation Results: {mission_plan.get('mission_id', 'Untitled')}",
        standard=SpecificationStandard.EASA_SC_VTOL
    )
    
    # Extract performance from results
    spec = SimulationResultSpecification(
        metadata=metadata,
        simulation_id=f"SIM_{mission_plan.get('mission_id', '000')}",
        vehicle_config=vehicle_config.name if vehicle_config else "",
        mission_config=mission_plan.get('mission_id', ''),
        
        success=results.get('success', True),
        flight_time=results.get('flight_time', 0),
        distance_flown=results.get('distance_flown', 0),
        energy_consumed=results.get('energy_consumed', 0),
        
        trajectory_points=len(results.get('trajectory', [])),
        max_altitude=max((s.get('position', {}).get('z', 0) for s in results.get('trajectory', [])), default=0),
        max_speed=max((s.get('speed', 0) for s in results.get('trajectory', [])), default=0),
        
        phase_durations=results.get('phase_durations', {}),
        phase_energy=results.get('phase_energy', {}),
        
        conflicts_detected=results.get('conflicts_detected', 0),
        conflicts_resolved=results.get('conflicts_resolved', 0),
        min_separation=results.get('min_separation', 0)
    )
    
    return spec


# Convenience functions for common exports
def export_vehicle_config(config, filepath: str, format: ExportFormat = ExportFormat.JSON):
    """Export vehicle configuration"""
    spec = create_vehicle_spec_from_config(config)
    exporter = SpecificationExporter()
    return exporter.export(spec, filepath, format)


def export_mission_plan(plan: Dict, vehicle_config, filepath: str, format: ExportFormat = ExportFormat.JSON):
    """Export mission plan"""
    spec = create_mission_spec_from_plan(plan, vehicle_config)
    exporter = SpecificationExporter()
    return exporter.export(spec, filepath, format)


def export_simulation_results(results: Dict, vehicle_config, mission_plan: Dict, 
                              filepath: str, format: ExportFormat = ExportFormat.JSON):
    """Export simulation results"""
    spec = create_simulation_spec(results, vehicle_config, mission_plan)
    exporter = SpecificationExporter()
    return exporter.export(spec, filepath, format)


def export_complete_mission_package(vehicle_config, mission_plan: Dict, 
                                    simulation_results: Dict, output_dir: str):
    """Export complete mission package with all formats"""
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    base = vehicle_config.name.replace(' ', '_')
    
    # Export in multiple formats
    formats = [ExportFormat.JSON, ExportFormat.YAML, ExportFormat.KML, ExportFormat.GEOJSON]
    
    for fmt in formats:
        ext = fmt.value
        export_vehicle_config(vehicle_config, f"{output_dir}/{base}_vehicle.{ext}", fmt)
        export_mission_plan(mission_plan, vehicle_config, f"{output_dir}/{base}_mission.{ext}", fmt)
        export_simulation_results(simulation_results, vehicle_config, mission_plan, 
                                 f"{output_dir}/{base}_results.{ext}", fmt)
    
    # Create summary README
    readme = f"""# {vehicle_config.name} Mission Package

## Contents
- Vehicle Specification
- Mission Plan
- Simulation Results

## Formats
- JSON (machine readable)
- YAML (human readable)
- KML (Google Earth)
- GeoJSON (GIS)

## Vehicle Summary
- Category: {vehicle_config.category}
- Max Takeoff Mass: {vehicle_config.max_takeoff_mass} kg
- Max Cruise Speed: {vehicle_config.max_cruise_speed} m/s
- Max Range: {vehicle_config.max_range/1000:.1f} km
- Noise (Hover): {vehicle_config.noise_hover_sepl} dBA @ 50m
- Noise (Cruise): {vehicle_config.noise_cruise_sepl} dBA @ 150m

## Mission
- Type: {mission_plan.get('mission_type', 'transport')}
- Priority: {mission_plan.get('priority', 'normal')}
- Origin: {mission_plan.get('origin', {})}
- Destination: {mission_plan.get('destination', {})}

## Simulation Results
- Success: {simulation_results.get('success', True)}
- Flight Time: {simulation_results.get('flight_time', 0):.1f} s
- Distance: {simulation_results.get('distance_flown', 0)/1000:.1f} km
- Energy Consumed: {simulation_results.get('energy_consumed', 0)/3.6e6:.2f} kWh
"""
    
    with open(f"{output_dir}/README.md", 'w') as f:
        f.write(readme)
    
    return True