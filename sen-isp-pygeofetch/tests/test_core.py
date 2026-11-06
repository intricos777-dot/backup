# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Unit tests for core models."""

from datetime import datetime, timezone

from sen_isp.core.models import (
    CoverageReport,
    DataAsset,
    GroundStation,
    ProviderName,
    SearchResult,
)


def test_search_result_creation():
    """Test creating a SearchResult."""
    result = SearchResult(
        provider=ProviderName.COPERNICUS,
        collection="S2MSI1C",
        acquisition_date=datetime(2025, 6, 15, tzinfo=timezone.utc),
        cloud_cover_pct=12.5,
    )
    assert result.id is not None
    assert result.provider == ProviderName.COPERNICUS
    assert result.is_usable is False  # No assets


def test_search_result_with_assets():
    """Test SearchResult with assets."""
    asset = DataAsset(url="https://example.com/data.zip", name="data.zip")
    result = SearchResult(
        provider=ProviderName.USGS,
        collection="landsat-9-c2l2-sr",
        acquisition_date=datetime(2025, 6, 15, tzinfo=timezone.utc),
        assets=[asset],
    )
    assert result.is_usable is True
    assert len(result.assets) == 1


def test_coverage_report():
    """Test CoverageReport creation."""
    report = CoverageReport(
        ground_station_name="Mbabane Edge Node",
        latitude=-25.5,
        longitude=33.5,
        available_scenes=15,
        avg_cloud_cover=18.3,
    )
    assert report.ground_station_name == "Mbabane Edge Node"
    assert report.available_scenes == 15


def test_ground_station_validation():
    """Test ground station lat/lon validation."""
    # Valid
    station = GroundStation(name="Test", latitude=-25.5, longitude=33.5)
    assert station.latitude == -25.5

    # Invalid latitude
    import pytest
    with pytest.raises(Exception):
        GroundStation(name="Test", latitude=91.0, longitude=0.0)


def test_provider_name_enum():
    """Test ProviderName enum."""
    assert ProviderName.COPERNICUS.value == "copernicus"
    assert ProviderName.USGS.value == "usgs"
