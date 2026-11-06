# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""SEN-ISP PyGeoFetch configuration and settings."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ProviderCredentials(BaseModel):
    """Credentials for a satellite data provider."""

    provider: str
    username: str | None = None
    password: str | None = None
    api_key: str | None = None
    token: str | None = None
    endpoint: str | None = None


class GroundStation(BaseModel):
    """A SEN-ISP ground station."""

    name: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    altitude_m: float = 0.0
    is_active: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)


class SENSettings(BaseSettings):
    """Application settings loaded from environment."""

    model_config = SettingsConfigDict(
        env_prefix="SEN_ISP_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    data_dir: Path = Path("./data/sen-isp")
    download_parallel: int = 3
    max_cloud_cover: float = 20.0
    default_providers: list[str] = ["copernicus", "usgs"]
    request_timeout: int = 120
    max_retries: int = 3
    retry_backoff: float = 2.0

    @property
    def cache_dir(self) -> Path:
        return self.data_dir / "cache"

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def processed_dir(self) -> Path:
        return self.data_dir / "processed"


# Singleton settings
settings = SENSettings()
