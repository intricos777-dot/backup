# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Core data models for SEN-ISP PyGeoFetch."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class ProviderName(str, Enum):
    """Supported satellite data providers."""

    COPERNICUS = "copernicus"
    USGS = "usgs"
    NASA_EARTHDATA = "nasa_earthdata"
    OPENTOPOGRAPHY = "opentopography"
    PLANETARY_COMPUTER = "planetary_computer"


class DataAsset(BaseModel):
    """A single downloadable asset within a search result."""

    url: str
    name: str
    media_type: str = "application/octet-stream"
    size_bytes: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class SearchResult(BaseModel):
    """A satellite imagery search result."""

    id: str = Field(default_factory=lambda: str(uuid4())[:12])
    provider: ProviderName
    collection: str
    acquisition_date: datetime
    cloud_cover_pct: float | None = None
    footprint: dict[str, Any] | None = None  # GeoJSON polygon
    bbox: tuple[float, float, float, float] | None = None  # (minx, miny, maxx, maxy)
    assets: list[DataAsset] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @property
    def is_usable(self) -> bool:
        """Check if this result has downloadable assets."""
        return len(self.assets) > 0


class SearchRequest(BaseModel):
    """Parameters for a satellite imagery search."""

    providers: list[ProviderName] = Field(default_factory=list)
    bbox: tuple[float, float, float, float] | None = None
    lat: float | None = None
    lon: float | None = None
    radius_km: float | None = None
    start_date: str | None = None
    end_date: str | None = None
    cloud_cover_max: float | None = None
    collections: list[str] = Field(default_factory=list)
    limit: int = 10
    extra: dict[str, Any] = Field(default_factory=dict)


class DownloadRequest(BaseModel):
    """Parameters for downloading search results."""

    results: list[SearchResult] = Field(default_factory=list)
    output_dir: str = "./data/sen-isp/raw"
    parallel: int = 3
    overwrite: bool = False


class CoverageReport(BaseModel):
    """Coverage analysis for a ground station."""

    ground_station_name: str
    latitude: float
    longitude: float
    available_scenes: int = 0
    date_range_start: datetime | None = None
    date_range_end: datetime | None = None
    avg_cloud_cover: float | None = None
    providers: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=dict)
