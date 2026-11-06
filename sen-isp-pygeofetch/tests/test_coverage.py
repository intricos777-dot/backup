# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Unit tests for coverage analyzer."""

import math

from sen_isp.config.settings import GroundStation
from sen_isp.coverage.analyzer import CoverageAnalyzer


def test_point_in_footprint_simple_square():
    """Test point-in-polygon with a simple square."""
    analyzer = CoverageAnalyzer()

    # Square around (0,0)
    square = {
        "type": "Polygon",
        "coordinates": [
            [[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]
        ],
    }

    assert analyzer.point_in_footprint(0, 0, square) is True
    assert analyzer.point_in_footprint(0.5, 0.5, square) is True
    assert analyzer.point_in_footprint(2, 2, square) is False
    assert analyzer.point_in_footprint(-2, 0, square) is False


def test_point_in_footprint_realistic_footprint():
    """Test with a realistic satellite footprint."""
    analyzer = CoverageAnalyzer()

    # Rough Sentinel-2 footprint over southern Africa
    footprint = {
        "type": "Polygon",
        "coordinates": [
            [
                [32.0, -26.0],
                [34.0, -26.0],
                [34.0, -24.0],
                [32.0, -24.0],
                [32.0, -26.0],
            ]
        ],
    }

    # Mbabane approx -25.5, 33.5
    assert analyzer.point_in_footprint(-25.5, 33.5, footprint) is True
    # Harare approx -17.8, 31.0 — outside
    assert analyzer.point_in_footprint(-17.8, 31.0, footprint) is False


def test_footprint_area_calculation():
    """Test footprint area calculation."""
    analyzer = CoverageAnalyzer()

    # Square roughly 1 degree x 1 degree at equator (~12,300 km²)
    square = {
        "type": "Polygon",
        "coordinates": [
            [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]
        ],
    }

    area = analyzer.compute_footprint_area_km2(square)
    assert area is not None
    # Should be roughly 12,300 km² (within 20%)
    assert 10_000 < area < 15_000


def test_elevation_angle():
    """Test elevation angle calculation."""
    analyzer = CoverageAnalyzer()
    station = GroundStation(name="Test", latitude=-25.5, longitude=33.5)

    angle = analyzer.compute_elevation_angle(station, satellite_altitude_km=786.0)
    assert angle > 0
    assert angle < 90


def test_find_scenes_for_station():
    """Test finding scenes that cover a station."""
    analyzer = CoverageAnalyzer()
    station = GroundStation(name="Mbabane", latitude=-25.5, longitude=33.5)

    footprints = [
        {
            "type": "Polygon",
            "coordinates": [
                [[32.0, -26.0], [34.0, -26.0], [34.0, -24.0], [32.0, -24.0], [32.0, -26.0]]
            ],
        },
        {
            "type": "Polygon",
            "coordinates": [
                [[30.0, -28.0], [32.0, -28.0], [32.0, -26.0], [30.0, -26.0], [30.0, -28.0]]
            ],
        },
    ]

    covering = analyzer.find_scenes_for_station(station, footprints)
    assert 0 in covering  # First footprint covers the station
    assert 1 not in covering  # Second footprint doesn't


def test_coverage_score():
    """Test coverage score calculation."""
    analyzer = CoverageAnalyzer()
    station = GroundStation(name="Mbabane", latitude=-25.5, longitude=33.5)

    footprints = [
        {
            "type": "Polygon",
            "coordinates": [
                [[32.0, -26.0], [34.0, -26.0], [34.0, -24.0], [32.0, -24.0], [32.0, -26.0]]
            ],
        },
        {
            "type": "Polygon",
            "coordinates": [
                [[32.0, -26.0], [34.0, -26.0], [34.0, -24.0], [32.0, -24.0], [32.0, -26.0]]
            ],
        },
        {
            "type": "Polygon",
            "coordinates": [
                [[30.0, -28.0], [32.0, -28.0], [32.0, -26.0], [30.0, -26.0], [30.0, -28.0]]
            ],
        },
    ]

    score = analyzer.compute_station_coverage_score(station, footprints)
    assert score["coverage_ratio"] == 2 / 3
    assert score["covering_scenes"] == 2
    assert score["score"] > 60  # ~66.7
