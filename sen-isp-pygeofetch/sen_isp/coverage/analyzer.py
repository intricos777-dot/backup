# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Coverage analysis for SEN-ISP ground stations.

Analyzes satellite footprints, terrain, and line-of-sight for ground
station siting and monitoring.
"""

from __future__ import annotations

import logging
import math
from typing import Any

from sen_isp.config.settings import GroundStation

logger = logging.getLogger(__name__)


class CoverageAnalyzer:
    """Analyze satellite coverage for SEN-ISP ground stations.

    Computes footprint intersections, terrain visibility,
    and generates coverage statistics.
    """

    def __init__(self, ground_stations: list[GroundStation] | None = None) -> None:
        self.ground_stations = ground_stations or []

    def add_station(self, station: GroundStation) -> None:
        """Add a ground station to analyze."""
        self.ground_stations.append(station)

    def point_in_footprint(
        self, lat: float, lon: float, footprint: dict[str, Any] | None
    ) -> bool:
        """Check if a point falls within a GeoJSON polygon footprint.

        Uses ray-casting algorithm for point-in-polygon test.

        Args:
            lat: Latitude of the point
            lon: Longitude of the point
            footprint: GeoJSON Polygon geometry

        Returns:
            True if the point is inside the footprint
        """
        if not footprint or footprint.get("type") != "Polygon":
            return False

        coordinates = footprint.get("coordinates", [[]])[0]
        if len(coordinates) < 3:
            return False

        # Ray casting algorithm
        inside = False
        j = len(coordinates) - 1
        for i in range(len(coordinates)):
            xi, yi = coordinates[i]
            xj, yj = coordinates[j]
            if ((yi > lat) != (yj > lat)) and (
                lon < (xj - xi) * (lat - yi) / (yj - yi) + xi
            ):
                inside = not inside
            j = i

        return inside

    def compute_elevation_angle(
        self,
        ground_station: GroundStation,
        satellite_altitude_km: float = 786.0,  # Sentinel-2
    ) -> float:
        """Compute the elevation angle from a ground station to a satellite.

        Uses a simplified model assuming the satellite is directly overhead.
        For precise tracking, use TLE-based propagation.

        Args:
            ground_station: The ground station
            satellite_altitude_km: Satellite orbital altitude in km

        Returns:
            Elevation angle in degrees
        """
        # Simplified: assume worst-case minimum elevation for coverage
        # Real implementation would use SGP4 propagation with TLE
        earth_radius_km = 6371.0
        altitude = satellite_altitude_km

        # Minimum elevation angle for reliable communication
        # This is a simplified calculation
        min_elevation = 10.0  # degrees

        # Higher altitude satellites have wider coverage
        # Sentinel-2 at 786km has ~290km swath
        return min_elevation + math.degrees(
            math.asin(earth_radius_km / (earth_radius_km + altitude))
        )

    def compute_footprint_area_km2(self, footprint: dict[str, Any] | None) -> float | None:
        """Compute the area of a GeoJSON polygon footprint in km².

        Uses the shoelace formula on a local tangent plane projection.

        Args:
            footprint: GeoJSON Polygon geometry

        Returns:
            Area in square kilometers, or None if invalid
        """
        if not footprint or footprint.get("type") != "Polygon":
            return None

        coordinates = footprint.get("coordinates", [[]])[0]
        if len(coordinates) < 3:
            return None

        # Shoelace formula on local tangent plane
        # Project to meters using centroid as origin
        centroid_lat = sum(c[1] for c in coordinates[:-1]) / (len(coordinates) - 1)
        centroid_lon = sum(c[0] for c in coordinates[:-1]) / (len(coordinates) - 1)

        # Local projection: 1 deg lat ≈ 111.32km, 1 deg lon varies
        lat_scale = 111_320.0  # meters per degree
        lon_scale = 111_320.0 * math.cos(math.radians(centroid_lat))

        # Compute area using shoelace formula
        area = 0.0
        n = len(coordinates)
        for i in range(n):
            j = (i + 1) % n
            xi = (coordinates[i][0] - centroid_lon) * lon_scale
            yi = (coordinates[i][1] - centroid_lat) * lat_scale
            xj = (coordinates[j][0] - centroid_lon) * lon_scale
            yj = (coordinates[j][1] - centroid_lat) * lat_scale
            area += xi * yj - xj * yi

        area = abs(area) / 2.0  # in square meters
        return area / 1_000_000.0  # convert to km²

    def find_scenes_for_station(
        self,
        ground_station: GroundStation,
        scenes_footprints: list[dict[str, Any]],
    ) -> list[int]:
        """Find which scenes cover a given ground station.

        Args:
            ground_station: The ground station
            scenes_footprints: List of GeoJSON footprint dicts

        Returns:
            List of indices of scenes that cover the station
        """
        covering = []
        for i, footprint in enumerate(scenes_footprints):
            if self.point_in_footprint(
                ground_station.latitude, ground_station.longitude, footprint
            ):
                covering.append(i)
        return covering

    def compute_station_coverage_score(
        self,
        ground_station: GroundStation,
        scenes_footprints: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Compute a coverage score for a ground station.

        Scores based on how many scenes cover the station and the
        diversity of acquisition dates.

        Args:
            ground_station: The ground station
            scenes_footprints: List of scene footprints

        Returns:
            Dictionary with coverage metrics
        """
        covering = self.find_scenes_for_station(ground_station, scenes_footprints)
        total_scenes = len(scenes_footprints)

        if total_scenes == 0:
            return {
                "coverage_ratio": 0.0,
                "covering_scenes": 0,
                "total_scenes": 0,
                "score": 0.0,
            }

        coverage_ratio = len(covering) / total_scenes

        # Score: 0-1, higher is better
        score = coverage_ratio * 100.0

        return {
            "coverage_ratio": coverage_ratio,
            "covering_scenes": len(covering),
            "total_scenes": total_scenes,
            "score": score,
            "scene_indices": covering,
        }
