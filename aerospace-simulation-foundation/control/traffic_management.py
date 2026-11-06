# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""
Collision Avoidance & Urban Air Traffic Management
Implements UTM (UAS Traffic Management), detect-and-avoid, and corridor management
"""

import math
import random
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Set
from enum import Enum
import sys
sys.path.insert(0, '/home/livings/aerospace-simulation-foundation')

from physics.foundations import Vector3D


class AirspaceClass(Enum):
    """Airspace classification for urban operations"""
    CLASS_A = "class_a"      # Controlled, IFR only
    CLASS_B = "class_b"      # Major airport surface area
    CLASS_C = "class_c"      # Airport surface area
    CLASS_D = "class_d"      # Tower-controlled airport
    CLASS_E = "class_e"      # Controlled airspace
    CLASS_G = "class_g"      # Uncontrolled
    UAM_CORRIDOR = "uam_corridor"  # Urban Air Mobility corridor
    VERTIPORT_SURFACE = "vertiport_surface"  # Vertiport surface area
    NO_FLY_ZONE = "no_fly_zone"  # Restricted/prohibited
    GEOFENCE = "geofence"    # Dynamic geofence


class ConflictSeverity(Enum):
    """Conflict severity levels"""
    NONE = "none"
    ADVISORY = "advisory"        # Traffic advisory
    CAUTION = "caution"          # Caution alert
    WARNING = "warning"          # Warning alert
    CRITICAL = "critical"        # Imminent collision


class AvoidanceManeuver(Enum):
    """Standard avoidance maneuver types"""
    NONE = "none"
    CLIMB = "climb"
    DESCEND = "descend"
    TURN_LEFT = "turn_left"
    TURN_RIGHT = "turn_right"
    SLOW_DOWN = "slow_down"
    SPEED_UP = "speed_up"
    VERTICAL_S = "vertical_s"    # Climb then descend
    HORIZONTAL_S = "horizontal_s"  # Turn left then right
    HOVER_HOLD = "hover_hold"    # VTOL specific
    EMERGENCY_LAND = "emergency_land"


@dataclass
class AircraftState:
    """State of an aircraft in the airspace"""
    id: str
    position: Vector3D
    velocity: Vector3D
    heading: float = 0.0  # radians
    altitude: float = 0.0  # meters AGL
    aircraft_type: str = "evtol"
    size: float = 5.0  # meters (wingspan/rotor diameter)
    max_speed: float = 50.0  # m/s
    max_climb_rate: float = 5.0  # m/s
    max_turn_rate: float = math.radians(15)  # rad/s
    intent: Optional[Dict] = None  # Flight plan intent
    timestamp: float = 0.0
    
    def predicted_position(self, dt: float) -> Vector3D:
        """Predict position after dt seconds"""
        return self.position + self.velocity * dt
    
    def distance_to(self, other: 'AircraftState') -> float:
        """3D distance to another aircraft"""
        return (self.position - other.position).magnitude()
    
    def horizontal_distance_to(self, other: 'AircraftState') -> float:
        """Horizontal distance to another aircraft"""
        dx = self.position.x - other.position.x
        dy = self.position.y - other.position.y
        return math.sqrt(dx*dx + dy*dy)
    
    def vertical_separation(self, other: 'AircraftState') -> float:
        """Vertical separation from another aircraft"""
        return abs(self.altitude - other.altitude)


@dataclass
class Conflict:
    """Represents a conflict between two aircraft"""
    aircraft_a: str
    aircraft_b: str
    time_to_cpa: float  # Time to closest point of approach (s)
    distance_at_cpa: float  # Distance at CPA (m)
    vertical_sep_at_cpa: float  # Vertical separation at CPA (m)
    severity: ConflictSeverity
    recommended_maneuver_a: AvoidanceManeuver = AvoidanceManeuver.NONE
    recommended_maneuver_b: AvoidanceManeuver = AvoidanceManeuver.NONE
    resolution_time: float = 0.0  # Time to resolve
    
    def __lt__(self, other):
        return self.time_to_cpa < other.time_to_cpa


@dataclass
class Corridor:
    """UAM corridor definition"""
    name: str
    centerline: List[Vector3D]  # Waypoints defining centerline
    width: float = 200.0  # meters
    min_altitude: float = 50.0  # meters AGL
    max_altitude: float = 400.0  # meters AGL
    speed_limit: float = 50.0  # m/s
    direction: str = "bidirectional"  # "one_way", "bidirectional"
    lanes: int = 2  # Number of lanes per direction
    layer_altitudes: List[float] = field(default_factory=list)  # Altitude layers
    
    def get_lane_center(self, lane: int, direction: int, distance_along: float) -> Vector3D:
        """Get center position of a lane at distance along corridor"""
        # Simplified: interpolate along centerline
        if not self.centerline:
            return Vector3D()
        
        total_length = 0.0
        segments = []
        for i in range(len(self.centerline) - 1):
            seg_len = (self.centerline[i+1] - self.centerline[i]).magnitude()
            segments.append((self.centerline[i], self.centerline[i+1], seg_len))
            total_length += seg_len
        
        # Find segment
        remaining = distance_along
        for start, end, seg_len in segments:
            if remaining <= seg_len:
                t = remaining / seg_len if seg_len > 0 else 0
                base_pos = start + (end - start) * t
                
                # Apply lane offset
                if seg_len > 0:
                    direction_vec = (end - start).normalized()
                    # Perpendicular offset
                    perp = Vector3D(-direction_vec.y, direction_vec.x, 0)
                    lane_width = self.width / self.lanes
                    offset = perp * (lane * lane_width * direction)
                    return base_pos + offset
                return base_pos
            remaining -= seg_len
        
        return self.centerline[-1]
    
    def is_in_corridor(self, position: Vector3D, altitude: float, tolerance: float = 50.0) -> bool:
        """Check if position is within corridor bounds"""
        if altitude < self.min_altitude - tolerance or altitude > self.max_altitude + tolerance:
            return False
        
        # Check horizontal distance to centerline
        min_dist = float('inf')
        for i in range(len(self.centerline) - 1):
            start = self.centerline[i]
            end = self.centerline[i+1]
            
            # Distance from point to line segment
            seg = end - start
            seg_len = seg.magnitude()
            if seg_len == 0:
                dist = (position - start).magnitude()
            else:
                t = max(0, min(1, ((position - start).x * seg.x + (position - start).y * seg.y) / (seg_len**2)))
                closest = start + seg * t
                dist = (position - closest).magnitude()
            
            min_dist = min(min_dist, dist)
        
        return min_dist <= self.width / 2 + tolerance


@dataclass
class Vertiport:
    """Vertiport definition for UAM operations"""
    id: str
    name: str
    position: Vector3D
    elevation: float = 0.0  # meters MSL
    pads: int = 2  # Number of landing pads
    charging: bool = True
    max_aircraft: int = 4
    approach_paths: List[List[Vector3D]] = field(default_factory=list)  # Approach waypoints
    departure_paths: List[List[Vector3D]] = field(default_factory=list)
    noise_abatement: bool = True
    curfew_start: float = 22.0  # 24hr format
    curfew_end: float = 6.0
    current_occupancy: int = 0
    scheduled_operations: List[Dict] = field(default_factory=list)
    
    def can_accept_arrival(self, aircraft_size: float) -> bool:
        return self.current_occupancy < self.max_aircraft
    
    def request_landing_slot(self, aircraft_id: str, eta: float) -> bool:
        if self.can_accept_arrival(5.0):
            self.scheduled_operations.append({
                'aircraft_id': aircraft_id,
                'type': 'landing',
                'time': eta
            })
            return True
        return False
    
    def release_landing_slot(self, aircraft_id: str):
        self.scheduled_operations = [
            op for op in self.scheduled_operations 
            if op['aircraft_id'] != aircraft_id
        ]


class DetectAndAvoid:
    """
    Detect and Avoid (DAA) system for VTOL aircraft
    Implements ACAS XU-like logic for urban operations
    """
    
    def __init__(self, ownship_id: str, config: Dict = None):
        self.ownship_id = ownship_id
        self.config = config or {}
        
        # Detection thresholds
        self.detection_range = self.config.get('detection_range', 2000.0)  # m
        self.track_range = self.config.get('track_range', 1500.0)  # m
        
        # Alert thresholds (TA = Traffic Advisory, RA = Resolution Advisory)
        self.ta_horizontal = self.config.get('ta_horizontal', 500.0)  # m
        self.ta_vertical = self.config.get('ta_vertical', 100.0)  # m
        self.ta_time = self.config.get('ta_time', 30.0)  # s
        
        self.ra_horizontal = self.config.get('ra_horizontal', 200.0)  # m
        self.ra_vertical = self.config.get('ra_vertical', 50.0)  # m
        self.ra_time = self.config.get('ra_time', 15.0)  # s
        
        # Critical thresholds
        self.critical_horizontal = self.config.get('critical_horizontal', 50.0)  # m
        self.critical_vertical = self.config.get('critical_vertical', 10.0)  # m
        
        # State
        self.tracks: Dict[str, AircraftState] = {}
        self.conflicts: List[Conflict] = []
        self.alerts: List[Dict] = []
        
        # Performance
        self.max_maneuver_g = self.config.get('max_maneuver_g', 0.5)
        self.response_time = self.config.get('response_time', 2.0)  # s
    
    def update_tracks(self, tracks: List[AircraftState], current_time: float):
        """Update traffic tracks"""
        self.tracks = {t.id: t for t in tracks if t.id != self.ownship_id}
        
        # Remove stale tracks (> 10s old)
        self.tracks = {
            k: v for k, v in self.tracks.items() 
            if current_time - v.timestamp < 10.0
        }
    
    def detect_conflicts(self, ownship: AircraftState, lookahead_time: float = 60.0) -> List[Conflict]:
        """Detect conflicts with all tracked aircraft"""
        conflicts = []
        
        for intruder_id, intruder in self.tracks.items():
            conflict = self._compute_conflict(ownship, intruder, lookahead_time)
            if conflict:
                conflicts.append(conflict)
        
        # Sort by time to CPA
        conflicts.sort()
        self.conflicts = conflicts
        return conflicts
    
    def _compute_conflict(self, ownship: AircraftState, intruder: AircraftState,
                          lookahead: float) -> Optional[Conflict]:
        """Compute conflict between ownship and intruder"""
        # Relative position and velocity
        rel_pos = intruder.position - ownship.position
        rel_vel = intruder.velocity - ownship.velocity
        
        # Time to closest point of approach
        rel_speed_sq = rel_vel.x**2 + rel_vel.y**2 + rel_vel.z**2
        if rel_speed_sq < 0.01:
            # Nearly parallel tracks
            t_cpa = 0.0
        else:
            t_cpa = -(rel_pos.x * rel_vel.x + rel_pos.y * rel_vel.y + rel_pos.z * rel_vel.z) / rel_speed_sq
            t_cpa = max(0.0, min(t_cpa, lookahead))
        
        # Position at CPA
        ownship_cpa = ownship.position + ownship.velocity * t_cpa
        intruder_cpa = intruder.position + intruder.velocity * t_cpa
        
        # Separation at CPA
        horiz_sep = math.sqrt(
            (ownship_cpa.x - intruder_cpa.x)**2 + 
            (ownship_cpa.y - intruder_cpa.y)**2
        )
        vert_sep = abs(ownship_cpa.z - intruder_cpa.z)
        total_sep = math.sqrt(horiz_sep**2 + vert_sep**2)
        
        # Determine severity
        severity = ConflictSeverity.NONE
        if total_sep < self.critical_horizontal or vert_sep < self.critical_vertical:
            severity = ConflictSeverity.CRITICAL
        elif horiz_sep < self.ra_horizontal and vert_sep < self.ra_vertical and t_cpa < self.ra_time:
            severity = ConflictSeverity.WARNING
        elif horiz_sep < self.ta_horizontal and vert_sep < self.ta_vertical and t_cpa < self.ta_time:
            severity = ConflictSeverity.CAUTION
        elif horiz_sep < self.ta_horizontal * 2 and vert_sep < self.ta_vertical * 2 and t_cpa < self.ta_time * 2:
            severity = ConflictSeverity.ADVISORY
        
        if severity == ConflictSeverity.NONE:
            return None
        
        # Recommend maneuver
        maneuver_a, maneuver_b = self._recommend_maneuver(ownship, intruder, horiz_sep, vert_sep, severity)
        
        return Conflict(
            aircraft_a=ownship.id,
            aircraft_b=intruder.id,
            time_to_cpa=t_cpa,
            distance_at_cpa=total_sep,
            vertical_sep_at_cpa=vert_sep,
            severity=severity,
            recommended_maneuver_a=maneuver_a,
            recommended_maneuver_b=maneuver_b,
            resolution_time=self._estimate_resolution_time(severity, horiz_sep, vert_sep)
        )
    
    def _recommend_maneuver(self, ownship: AircraftState, intruder: AircraftState,
                            horiz_sep: float, vert_sep: float,
                            severity: ConflictSeverity) -> Tuple[AvoidanceManeuver, AvoidanceManeuver]:
        """Recommend avoidance maneuver"""
        if severity in [ConflictSeverity.CRITICAL, ConflictSeverity.WARNING]:
            # Determine relative geometry
            rel_pos = intruder.position - ownship.position
            rel_vel = intruder.velocity - ownship.velocity
            
            # Bearing to intruder
            bearing = math.atan2(rel_pos.y, rel_pos.x)
            rel_bearing = bearing - ownship.heading
            rel_bearing = (rel_bearing + math.pi) % (2 * math.pi) - math.pi
            
            # Vertical situation
            alt_diff = intruder.altitude - ownship.altitude
            
            if vert_sep < horiz_sep:
                # Vertical maneuver preferred
                if alt_diff > 0:
                    # Intruder above - descend
                    return AvoidanceManeuver.DESCEND, AvoidanceManeuver.CLIMB
                else:
                    # Intruder below - climb
                    return AvoidanceManeuver.CLIMB, AvoidanceManeuver.DESCEND
            else:
                # Horizontal maneuver
                if rel_bearing > 0:
                    # Intruder to left - turn right
                    return AvoidanceManeuver.TURN_RIGHT, AvoidanceManeuver.TURN_LEFT
                else:
                    # Intruder to right - turn left
                    return AvoidanceManeuver.TURN_LEFT, AvoidanceManeuver.TURN_RIGHT
        
        return AvoidanceManeuver.NONE, AvoidanceManeuver.NONE
    
    def _estimate_resolution_time(self, severity: ConflictSeverity, 
                                  horiz_sep: float, vert_sep: float) -> float:
        """Estimate time to resolve conflict"""
        base_times = {
            ConflictSeverity.ADVISORY: 60.0,
            ConflictSeverity.CAUTION: 30.0,
            ConflictSeverity.WARNING: 15.0,
            ConflictSeverity.CRITICAL: 5.0
        }
        return base_times.get(severity, 60.0)
    
    def get_alerts(self, ownship: AircraftState) -> List[Dict]:
        """Get current alerts for ownship"""
        alerts = []
        for conflict in self.conflicts:
            if conflict.severity in [ConflictSeverity.CAUTION, ConflictSeverity.WARNING, ConflictSeverity.CRITICAL]:
                alerts.append({
                    'type': conflict.severity.value,
                    'intruder_id': conflict.aircraft_b,
                    'time_to_cpa': conflict.time_to_cpa,
                    'distance': conflict.distance_at_cpa,
                    'maneuver': conflict.recommended_maneuver_a.value,
                    'vertical_sep': conflict.vertical_sep_at_cpa
                })
        return alerts


class UrbanAirTrafficManager:
    """
    Urban Air Traffic Management (UTM) system
    Manages corridor allocation, vertiport scheduling, and strategic deconfliction
    """
    
    def __init__(self, region_bounds: Tuple[Vector3D, Vector3D] = None):
        self.region_bounds = region_bounds or (
            Vector3D(-50000, -50000, 0),
            Vector3D(50000, 50000, 1000)
        )
        
        self.corridors: Dict[str, Corridor] = {}
        self.vertiports: Dict[str, Vertiport] = {}
        self.aircraft: Dict[str, AircraftState] = {}
        self.flight_plans: Dict[str, List[Vector3D]] = {}
        self.active_conflicts: List[Conflict] = []
        
        # Strategic deconfliction
        self.reservation_grid: Dict[Tuple[int, int, int], List[str]] = {}  # 4D reservations
        self.grid_resolution = 100.0  # meters
        self.time_resolution = 30.0  # seconds
        
        # Metrics
        self.metrics = {
            'total_flights': 0,
            'conflicts_detected': 0,
            'conflicts_resolved': 0,
            'average_delay': 0.0
        }
    
    def add_corridor(self, corridor: Corridor):
        self.corridors[corridor.name] = corridor
    
    def add_vertiport(self, vertiport: Vertiport):
        self.vertiports[vertiport.id] = vertiport
    
    def register_aircraft(self, aircraft: AircraftState):
        self.aircraft[aircraft.id] = aircraft
    
    def unregister_aircraft(self, aircraft_id: str):
        if aircraft_id in self.aircraft:
            del self.aircraft[aircraft_id]
        if aircraft_id in self.flight_plans:
            del self.flight_plans[aircraft_id]
        self._clear_reservations(aircraft_id)
    
    def submit_flight_plan(self, aircraft_id: str, waypoints: List[Vector3D],
                           departure_time: float, cruise_altitude: float) -> bool:
        """Submit and validate flight plan"""
        # Check corridor compliance
        for wp in waypoints:
            if not self._is_in_valid_airspace(wp, cruise_altitude):
                return False
        
        # Check vertiport capacity
        if waypoints:
            origin_vert = self._find_nearest_vertiport(waypoints[0])
            dest_vert = self._find_nearest_vertiport(waypoints[-1])
            
            if origin_vert and not origin_vert.request_landing_slot(aircraft_id, departure_time):
                return False
            if dest_vert and not dest_vert.request_landing_slot(aircraft_id, departure_time + 1800):
                return False
        
        # Reserve 4D trajectory
        if not self._reserve_trajectory(aircraft_id, waypoints, departure_time):
            return False
        
        self.flight_plans[aircraft_id] = waypoints
        self.metrics['total_flights'] += 1
        return True
    
    def _is_in_valid_airspace(self, position: Vector3D, altitude: float) -> bool:
        """Check if position is in valid airspace (corridor or vertiport)"""
        # Check corridors
        for corridor in self.corridors.values():
            if corridor.is_in_corridor(position, altitude):
                return True
        
        # Check vertiport surface areas
        for vertiport in self.vertiports.values():
            dist = (position - vertiport.position).magnitude()
            if dist < 500.0:  # 500m radius around vertiport
                return True
        
        return False
    
    def _find_nearest_vertiport(self, position: Vector3D) -> Optional[Vertiport]:
        best = None
        best_dist = float('inf')
        for vertiport in self.vertiports.values():
            dist = (position - vertiport.position).magnitude()
            if dist < best_dist:
                best = vertiport
                best_dist = dist
        return best
    
    def _reserve_trajectory(self, aircraft_id: str, waypoints: List[Vector3D],
                            departure_time: float) -> bool:
        """Reserve 4D trajectory in grid"""
        # Simplified: check each segment
        for i in range(len(waypoints) - 1):
            start = waypoints[i]
            end = waypoints[i+1]
            dist = (end - start).magnitude()
            num_points = max(1, int(dist / self.grid_resolution))
            
            for j in range(num_points + 1):
                t = j / num_points
                pos = start + (end - start) * t
                est_time = departure_time + (dist / 30.0) * t  # Assume 30 m/s
                
                grid_key = self._position_time_to_grid(pos, est_time)
                
                if grid_key in self.reservation_grid:
                    # Check for conflicts
                    for other_id in self.reservation_grid[grid_key]:
                        if other_id != aircraft_id:
                            return False
                
                if grid_key not in self.reservation_grid:
                    self.reservation_grid[grid_key] = []
                self.reservation_grid[grid_key].append(aircraft_id)
        
        return True
    
    def _clear_reservations(self, aircraft_id: str):
        """Clear all reservations for an aircraft"""
        for key in list(self.reservation_grid.keys()):
            if aircraft_id in self.reservation_grid[key]:
                self.reservation_grid[key].remove(aircraft_id)
                if not self.reservation_grid[key]:
                    del self.reservation_grid[key]
    
    def _position_time_to_grid(self, pos: Vector3D, time: float) -> Tuple[int, int, int]:
        """Convert position and time to grid coordinates"""
        x = int(pos.x / self.grid_resolution)
        y = int(pos.y / self.grid_resolution)
        z = int(time / self.time_resolution)
        return (x, y, z)
    
    def update(self, dt: float, current_time: float):
        """Update traffic manager state"""
        # Update aircraft positions
        for aircraft in self.aircraft.values():
            aircraft.position = aircraft.predicted_position(dt)
            aircraft.timestamp = current_time
        
        # Detect conflicts
        daa = DetectAndAvoid("utm")
        daa.update_tracks(list(self.aircraft.values()), current_time)
        
        all_conflicts = []
        for aircraft in self.aircraft.values():
            conflicts = daa.detect_conflicts(aircraft, lookahead_time=60.0)
            all_conflicts.extend(conflicts)
        
        # Deduplicate conflicts
        seen = set()
        unique_conflicts = []
        for c in all_conflicts:
            key = tuple(sorted([c.aircraft_a, c.aircraft_b]))
            if key not in seen:
                seen.add(key)
                unique_conflicts.append(c)
        
        self.active_conflicts = unique_conflicts
        self.metrics['conflicts_detected'] = len(unique_conflicts)
        
        # Attempt strategic resolution
        self._resolve_conflicts_strategic()
    
    def _resolve_conflicts_strategic(self):
        """Resolve conflicts through strategic replanning"""
        for conflict in self.active_conflicts:
            if conflict.severity in [ConflictSeverity.WARNING, ConflictSeverity.CRITICAL]:
                # Try to replan one aircraft
                aircraft_a = self.aircraft.get(conflict.aircraft_a)
                aircraft_b = self.aircraft.get(conflict.aircraft_b)
                
                if aircraft_a and self._replan_avoidance(aircraft_a, conflict):
                    self.metrics['conflicts_resolved'] += 1
                elif aircraft_b and self._replan_avoidance(aircraft_b, conflict):
                    self.metrics['conflicts_resolved'] += 1
    
    def _replan_avoidance(self, aircraft: AircraftState, conflict: Conflict) -> bool:
        """Attempt to replan aircraft to avoid conflict"""
        # Simple: add offset to next waypoint
        if aircraft.id in self.flight_plans:
            waypoints = self.flight_plans[aircraft.id]
            if len(waypoints) > 1:
                # Add lateral offset to next waypoint
                next_wp = waypoints[1]
                intruder = self.aircraft.get(conflict.aircraft_b)
                
                if intruder:
                    # Compute avoidance vector
                    avoid_dir = (aircraft.position - intruder.position).normalized()
                    offset = avoid_dir * 200.0  # 200m offset
                    new_wp = next_wp + offset
                    
                    # Validate new waypoint
                    if self._is_in_valid_airspace(new_wp, new_wp.z):
                        # Clear old reservations
                        self._clear_reservations(aircraft.id)
                        
                        # Update waypoint
                        waypoints[1] = new_wp
                        
                        # Re-reserve
                        return self._reserve_trajectory(aircraft.id, waypoints, aircraft.timestamp)
        
        return False
    
    def get_traffic_picture(self, center: Vector3D, radius: float = 10000) -> List[AircraftState]:
        """Get traffic picture around a position"""
        traffic = []
        for aircraft in self.aircraft.values():
            dist = (aircraft.position - center).magnitude()
            if dist <= radius:
                traffic.append(aircraft)
        return traffic
    
    def get_metrics(self) -> Dict:
        return self.metrics.copy()


class GeofenceManager:
    """Dynamic geofence management for urban operations"""
    
    def __init__(self):
        self.geofences: Dict[str, Dict] = {}
        self.active_violations: Dict[str, List[str]] = {}  # geofence_id -> [aircraft_ids]
    
    def add_geofence(self, geofence_id: str, polygon: List[Vector3D],
                     min_alt: float = 0, max_alt: float = 10000,
                     geofence_type: str = "keep_out",
                     active: bool = True):
        """Add a geofence"""
        self.geofences[geofence_id] = {
            'id': geofence_id,
            'polygon': polygon,
            'min_alt': min_alt,
            'max_alt': max_alt,
            'type': geofence_type,  # keep_out, keep_in, warning
            'active': active,
            'created': 0.0
        }
    
    def remove_geofence(self, geofence_id: str):
        if geofence_id in self.geofences:
            del self.geofences[geofence_id]
    
    def check_violations(self, aircraft: Dict[str, AircraftState]) -> List[Dict]:
        """Check all aircraft against geofences"""
        violations = []
        
        for gf_id, gf in self.geofences.items():
            if not gf['active']:
                continue
            
            violators = []
            for ac_id, ac in aircraft.items():
                if self._point_in_polygon(ac.position, gf['polygon']):
                    if gf['min_alt'] <= ac.altitude <= gf['max_alt']:
                        violators.append(ac_id)
            
            if violators:
                self.active_violations[gf_id] = violators
                violations.append({
                    'geofence_id': gf_id,
                    'type': gf['type'],
                    'violators': violators,
                    'time': aircraft[violators[0]].timestamp if violators else 0
                })
            elif gf_id in self.active_violations:
                del self.active_violations[gf_id]
        
        return violations
    
    def _point_in_polygon(self, point: Vector3D, polygon: List[Vector3D]) -> bool:
        """Ray casting algorithm for point in polygon"""
        if len(polygon) < 3:
            return False
        
        x, y = point.x, point.y
        inside = False
        
        for i in range(len(polygon)):
            j = (i + 1) % len(polygon)
            xi, yi = polygon[i].x, polygon[i].y
            xj, yj = polygon[j].x, polygon[j].y
            
            if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
                inside = not inside
        
        return inside


def create_urban_utm_demo() -> UrbanAirTrafficManager:
    """Create a demo UTM system with sample corridors and vertiports"""
    utm = UrbanAirTrafficManager()
    
    # Add corridors
    utm.add_corridor(Corridor(
        name="Downtown_North_South",
        centerline=[
            Vector3D(0, -10000, 150),
            Vector3D(0, 0, 150),
            Vector3D(0, 10000, 150)
        ],
        width=300, min_altitude=100, max_altitude=300,
        speed_limit=40, lanes=2
    ))
    
    utm.add_corridor(Corridor(
        name="Downtown_East_West",
        centerline=[
            Vector3D(-10000, 0, 200),
            Vector3D(0, 0, 200),
            Vector3D(10000, 0, 200)
        ],
        width=300, min_altitude=150, max_altitude=350,
        speed_limit=40, lanes=2
    ))
    
    utm.add_corridor(Corridor(
        name="Airport_Connector",
        centerline=[
            Vector3D(0, 10000, 150),
            Vector3D(0, 20000, 300),
            Vector3D(0, 30000, 400)
        ],
        width=400, min_altitude=150, max_altitude=500,
        speed_limit=60, lanes=2
    ))
    
    # Add vertiports
    utm.add_vertiport(Vertiport(
        id="VERT_001",
        name="Downtown Central",
        position=Vector3D(0, 0, 150),
        elevation=50,
        pads=4,
        charging=True,
        max_aircraft=8,
        approach_paths=[
            [Vector3D(-2000, 0, 150), Vector3D(-1000, 0, 100), Vector3D(0, 0, 50)]
        ],
        departure_paths=[
            [Vector3D(0, 0, 50), Vector3D(1000, 0, 100), Vector3D(2000, 0, 150)]
        ]
    ))
    
    utm.add_vertiport(Vertiport(
        id="VERT_002",
        name="Financial District",
        position=Vector3D(2000, 3000, 180),
        elevation=80,
        pads=2,
        charging=True,
        max_aircraft=4
    ))
    
    utm.add_vertiport(Vertiport(
        id="VERT_003",
        name="Airport Hub",
        position=Vector3D(0, 30000, 400),
        elevation=200,
        pads=6,
        charging=True,
        max_aircraft=12
    ))
    
    return utm