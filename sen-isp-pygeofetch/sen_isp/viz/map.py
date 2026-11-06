# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""SEN-ISP coverage visualization.

Provides map-based visualization of ground stations, satellite footprints,
and coverage overlays for SEN-ISP infrastructure planning.
"""

from __future__ import annotations

import logging
from typing import Any

from sen_isp.config.settings import GroundStation

logger = logging.getLogger(__name__)


class SENCoverageMap:
    """Coverage map for SEN-ISP infrastructure.

    Visualizes ground stations, satellite footprints, and coverage zones.
    Uses folium as a lightweight, dependency-free default backend.
    Can be extended to use leafmap or matplotlib for advanced features.
    """

    def __init__(
        self,
        center: tuple[float, float] | None = None,
        zoom: int = 10,
    ) -> None:
        """Initialize the coverage map.

        Args:
            center: (lat, lon) center of the map
            zoom: Initial zoom level
        """
        self.center = center or (-25.0, 33.0)  # Default: eSwatini region
        self.zoom = zoom
        self._stations: list[dict[str, Any]] = []
        self._footprints: list[dict[str, Any]] = []
        self._markers: list[dict[str, Any]] = []

    def add_ground_station(
        self,
        lat: float,
        lon: float,
        label: str = "Ground Station",
        is_active: bool = True,
        metadata: dict[str, Any] | None = None,
    ) -> "SENCoverageMap":
        """Add a ground station marker to the map.

        Args:
            lat: Latitude
            lon: Longitude
            label: Station name/label
            is_active: Whether the station is active
            metadata: Additional station metadata

        Returns:
            Self for method chaining
        """
        self._stations.append({
            "lat": lat,
            "lon": lon,
            "label": label,
            "is_active": is_active,
            "metadata": metadata or {},
        })
        return self

    def add_satellite_footprint(
        self,
        footprint: dict[str, Any],
        label: str = "Satellite Footprint",
        color: str = "#3388ff",
        opacity: float = 0.3,
    ) -> "SENCoverageMap":
        """Add a satellite footprint polygon to the map.

        Args:
            footprint: GeoJSON Polygon geometry
            label: Label for the footprint
            color: Fill color (hex)
            opacity: Fill opacity (0-1)

        Returns:
            Self for method chaining
        """
        self._footprints.append({
            "geometry": footprint,
            "label": label,
            "color": color,
            "opacity": opacity,
        })
        return self

    def add_coverage_zone(
        self,
        lat: float,
        lon: float,
        radius_km: float,
        label: str = "Coverage Zone",
        color: str = "#00ff00",
    ) -> "SENCoverageMap":
        """Add a circular coverage zone around a point.

        Args:
            lat: Center latitude
            lon: Center longitude
            radius_km: Radius in kilometers
            label: Label for the zone
            color: Fill color (hex)

        Returns:
            Self for method chaining
        """
        self._markers.append({
            "type": "circle",
            "lat": lat,
            "lon": lon,
            "radius_km": radius_km,
            "label": label,
            "color": color,
        })
        return self

    def render_folium(self) -> Any:
        """Render the map using folium.

        Returns:
            folium.Map object

        Raises:
            ImportError: If folium is not installed
        """
        try:
            import folium
        except ImportError:
            raise ImportError(
                "folium is required for map rendering. "
                "Install with: pip install folium"
            )

        m = folium.Map(
            location=[self.center[0], self.center[1]],
            zoom_start=self.zoom,
            tiles="OpenStreetMap",
        )

        # Add satellite tile layer
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri",
            name="Satellite",
            overlay=False,
            control=True,
        ).add_to(m)

        # Add ground stations
        for station in self._stations:
            color = "green" if station["is_active"] else "red"
            folium.Marker(
                location=[station["lat"], station["lon"]],
                popup=station["label"],
                tooltip=station["label"],
                icon=folium.Icon(color=color, icon="satellite-dish", prefix="fa"),
            ).add_to(m)

        # Add footprints
        for fp in self._footprints:
            if fp["geometry"]:
                folium.GeoJson(
                    fp["geometry"],
                    name=fp["label"],
                    style_function=lambda _, c=fp["color"], o=fp["opacity"]: {
                        "fillColor": c,
                        "color": c,
                        "weight": 2,
                        "fillOpacity": o,
                    },
                ).add_to(m)

        # Add coverage zones
        for marker in self._markers:
            if marker["type"] == "circle":
                folium.Circle(
                    location=[marker["lat"], marker["lon"]],
                    radius=marker["radius_km"] * 1000,  # km to meters
                    popup=marker["label"],
                    color=marker["color"],
                    fill=True,
                    fill_opacity=0.2,
                ).add_to(m)

        # Add layer control
        folium.LayerControl().add_to(m)

        return m

    def show(self) -> Any:
        """Display the map (works in Jupyter notebooks).

        Returns:
            folium.Map object
        """
        return self.render_folium()

    def save(self, path: str) -> str:
        """Save the map to an HTML file.

        Args:
            path: Output file path

        Returns:
            Absolute path to the saved file
        """
        m = self.render_folium()
        m.save(path)
        logger.info(f"Map saved to: {path}")
        return path

    def render_text(self) -> str:
        """Render a text representation of the map (for CLI).

        Returns:
            String representation
        """
        lines = [
            "SEN-ISP Coverage Map",
            f"  Center: {self.center[0]:.3f}, {self.center[1]:.3f}",
            f"  Zoom: {self.zoom}",
            "",
            f"  Ground Stations ({len(self._stations)}):",
        ]
        for s in self._stations:
            status = "ACTIVE" if s["is_active"] else "INACTIVE"
            lines.append(f"    [{status}] {s['label']} @ ({s['lat']:.3f}, {s['lon']:.3f})")

        lines.append("")
        lines.append(f"  Satellite Footprints ({len(self._footprints)}):")
        for fp in self._footprints:
            lines.append(f"    - {fp['label']}")

        lines.append("")
        lines.append(f"  Coverage Zones ({len(self._markers)}):")
        for m in self._markers:
            if m["type"] == "circle":
                lines.append(
                    f"    - {m['label']} @ ({m['lat']:.3f}, {m['lon']:.3f}), "
                    f"r={m['radius_km']:.1f}km"
                )

        return "\n".join(lines)

    def __repr__(self) -> str:
        return (
            f"<SENCoverageMap(stations={len(self._stations)}, "
            f"footprints={len(self._footprints)})>"
        )
