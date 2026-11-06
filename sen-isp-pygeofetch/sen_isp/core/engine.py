# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Main SENGeoFetch engine.

Orchestrates multi-provider search, download, and coverage analysis
for the Space Edge Network ISP infrastructure.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from sen_isp.config.settings import ProviderCredentials, settings
from sen_isp.core.models import (
    CoverageReport,
    DownloadRequest,
    GroundStation,
    ProviderName,
    SearchRequest,
    SearchResult,
)
from sen_isp.providers.base import BaseProvider

logger = logging.getLogger(__name__)


class SENGeoFetch:
    """Main engine for satellite data operations in SEN-ISP.

    Usage:
        gf = SENGeoFetch()
        gf.add_credentials("copernicus", username="...", password="...")
        results = gf.search(providers=["copernicus"], bbox=(...), ...)
        gf.download(results, output="./data/")
    """

    def __init__(self) -> None:
        self._providers: dict[str, BaseProvider] = {}
        self._ground_stations: list[GroundStation] = []

    def add_credentials(
        self,
        provider: str,
        username: str | None = None,
        password: str | None = None,
        api_key: str | None = None,
        token: str | None = None,
        endpoint: str | None = None,
    ) -> None:
        """Add credentials for a provider.

        Args:
            provider: Provider name (e.g., "copernicus", "usgs")
            username: Username or API key ID
            password: Password or API secret
            api_key: API key (alternative to username/password)
            token: Bearer token
            endpoint: Custom API endpoint
        """
        creds = ProviderCredentials(
            provider=provider,
            username=username,
            password=password,
            api_key=api_key,
            token=token,
            endpoint=endpoint,
        )
        self._register_provider(provider, creds)
        logger.info(f"Added credentials for provider: {provider}")

    def add_ground_station(
        self,
        name: str,
        latitude: float,
        longitude: float,
        altitude_m: float = 0.0,
        is_active: bool = True,
        **metadata: Any,
    ) -> None:
        """Register a ground station for coverage analysis.

        Args:
            name: Station name
            latitude: Latitude (-90 to 90)
            longitude: Longitude (-180 to 180)
            altitude_m: Altitude in meters
            is_active: Whether the station is currently active
            **metadata: Additional station metadata
        """
        station = GroundStation(
            name=name,
            latitude=latitude,
            longitude=longitude,
            altitude_m=altitude_m,
            is_active=is_active,
            metadata=metadata,
        )
        self._ground_stations.append(station)
        logger.info(f"Added ground station: {name}")

    async def search_async(
        self,
        providers: list[str] | None = None,
        bbox: tuple[float, float, float, float] | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius_km: float | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        cloud_cover_max: float | None = None,
        collections: list[str] | None = None,
        limit: int = 10,
        **extra: Any,
    ) -> list[SearchResult]:
        """Search for satellite imagery across multiple providers.

        Runs searches in parallel across all specified providers.

        Args:
            providers: List of provider names to search. Uses defaults if None.
            bbox: Bounding box (minx, miny, maxx, maxy) in WGS84
            lat: Center latitude (alternative to bbox)
            lon: Center longitude (alternative to bbox)
            radius_km: Search radius around lat/lon
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            cloud_cover_max: Maximum cloud cover percentage
            collections: Dataset/collection names
            limit: Maximum results per provider
            **extra: Additional provider-specific parameters

        Returns:
            Combined list of search results from all providers
        """
        provider_names = providers or settings.default_providers

        request = SearchRequest(
            providers=[ProviderName(p) for p in provider_names],
            bbox=bbox,
            lat=lat,
            lon=lon,
            radius_km=radius_km,
            start_date=start_date,
            end_date=end_date,
            cloud_cover_max=cloud_cover_max,
            collections=collections or [],
            limit=limit,
            extra=extra,
        )

        # Run searches in parallel
        tasks = []
        for provider_name in provider_names:
            provider = self._providers.get(provider_name)
            if not provider:
                logger.warning(f"Provider not registered: {provider_name}")
                continue
            tasks.append(provider.search(request))

        if not tasks:
            logger.warning("No providers available for search")
            return []

        results_nested = await asyncio.gather(*tasks, return_exceptions=True)

        # Flatten and filter out errors
        all_results: list[SearchResult] = []
        for result in results_nested:
            if isinstance(result, Exception):
                logger.warning(f"Provider search failed: {result}")
                continue
            all_results.extend(result)

        # Sort by acquisition date, newest first
        all_results.sort(key=lambda r: r.acquisition_date, reverse=True)

        logger.info(
            f"Total results from {len(tasks)} providers: {len(all_results)}"
        )
        return all_results

    def search(self, **kwargs: Any) -> list[SearchResult]:
        """Synchronous wrapper for search_async."""
        return asyncio.run(self.search_async(**kwargs))

    async def download_async(
        self,
        results: list[SearchResult],
        output: str | None = None,
        parallel: int | None = None,
        overwrite: bool = False,
    ) -> list[str | None]:
        """Download search results in parallel.

        Args:
            results: Search results to download
            output: Output directory (uses settings default if None)
            parallel: Number of parallel downloads
            overwrite: Whether to overwrite existing files

        Returns:
            List of downloaded file paths (None for failed downloads)
        """
        output_dir = output or str(settings.raw_dir)
        parallel_count = parallel or settings.download_parallel

        # Group results by provider
        provider_results: dict[str, list[SearchResult]] = {}
        for result in results:
            provider_name = result.provider.value
            if provider_name not in provider_results:
                provider_results[provider_name] = []
            provider_results[provider_name].append(result)

        # Download from each provider
        all_paths: list[str | None] = []
        for provider_name, provider_results_list in provider_results.items():
            provider = self._providers.get(provider_name)
            if not provider:
                logger.warning(f"Provider not registered: {provider_name}")
                all_paths.extend([None] * len(provider_results_list))
                continue

            # Create semaphore for parallel downloads
            semaphore = asyncio.Semaphore(parallel_count)

            async def download_with_semaphore(result: SearchResult) -> str | None:
                async with semaphore:
                    try:
                        return await provider.download(result, output_dir)
                    except Exception as e:
                        logger.error(
                            f"Download failed for {result.id}: {e}"
                        )
                        return None

            tasks = [
                download_with_semaphore(r) for r in provider_results_list
            ]
            paths = await asyncio.gather(*tasks)
            all_paths.extend(paths)

        success_count = sum(1 for p in all_paths if p is not None)
        logger.info(
            f"Downloaded {success_count}/{len(results)} files to {output_dir}"
        )
        return all_paths

    def download(self, results: list[SearchResult], **kwargs: Any) -> list[str | None]:
        """Synchronous wrapper for download_async."""
        return asyncio.run(self.download_async(results, **kwargs))

    async def coverage_async(
        self,
        ground_station: GroundStation | None = None,
        providers: list[str] | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        cloud_cover_max: float | None = None,
        limit: int = 50,
    ) -> list[CoverageReport]:
        """Analyze satellite coverage for ground stations.

        Searches for available imagery over each registered ground station
        and produces a coverage report with recommendations.

        Args:
            ground_station: Specific station to analyze (all if None)
            providers: Providers to search
            start_date: Start date for search
            end_date: End date for search
            cloud_cover_max: Max cloud cover
            limit: Max scenes per report

        Returns:
            Coverage reports for each ground station
        """
        stations = (
            [ground_station] if ground_station else self._ground_stations
        )
        if not stations:
            logger.warning("No ground stations registered")
            return []

        reports = []
        for station in stations:
            # Create a bbox around the station
            # (roughly 10km box around the point)
            delta = 0.1  # roughly 11km at equator
            bbox = (
                station.longitude - delta,
                station.latitude - delta,
                station.longitude + delta,
                station.latitude + delta,
            )

            results = await self.search_async(
                providers=providers,
                bbox=bbox,
                start_date=start_date,
                end_date=end_date,
                cloud_cover_max=cloud_cover_max,
                limit=limit,
            )

            # Calculate statistics
            cloud_covers = [
                r.cloud_cover_pct
                for r in results
                if r.cloud_cover_pct is not None
            ]
            avg_cloud = (
                sum(cloud_covers) / len(cloud_covers)
                if cloud_covers
                else None
            )
            dates = [r.acquisition_date for r in results]
            unique_providers = list(set(r.provider.value for r in results))

            # Generate recommendations
            recommendations = []
            if not results:
                recommendations.append(
                    "No imagery available. Consider expanding date range or providers."
                )
            if avg_cloud is not None and avg_cloud > 30:
                recommendations.append(
                    f"High average cloud cover ({avg_cloud:.1f}%). "
                    "Consider SAR (Sentinel-1) for cloud-penetrating imagery."
                )
            if len(results) < 5:
                recommendations.append(
                    "Limited scenes available. Consider adding more providers."
                )

            report = CoverageReport(
                ground_station_name=station.name,
                latitude=station.latitude,
                longitude=station.longitude,
                available_scenes=len(results),
                date_range_start=min(dates) if dates else None,
                date_range_end=max(dates) if dates else None,
                avg_cloud_cover=avg_cloud,
                providers=unique_providers,
                recommendations=recommendations,
            )
            reports.append(report)

        return reports

    def coverage(self, **kwargs: Any) -> list[CoverageReport]:
        """Synchronous wrapper for coverage_async."""
        return asyncio.run(self.coverage_async(**kwargs))

    def _register_provider(
        self, provider_name: str, creds: ProviderCredentials
    ) -> None:
        """Register a provider instance with the given credentials."""
        provider_name = provider_name.lower()

        if provider_name == "copernicus":
            from sen_isp.providers.copernicus import CopernicusProvider

            self._providers[provider_name] = CopernicusProvider(creds)
        elif provider_name in ("usgs", "usgs_earth_explorer"):
            from sen_isp.providers.usgs import USGSProvider

            self._providers[provider_name] = USGSProvider(creds)
        else:
            raise ValueError(f"Unknown provider: {provider_name}")

    @property
    def registered_providers(self) -> list[str]:
        """List of registered provider names."""
        return list(self._providers.keys())

    @property
    def ground_stations(self) -> list[GroundStation]:
        """List of registered ground stations."""
        return self._ground_stations.copy()

    def __repr__(self) -> str:
        providers = ", ".join(self._providers.keys()) or "none"
        stations = len(self._ground_stations)
        return f"<SENGeoFetch(providers=[{providers}], stations={stations})>"
