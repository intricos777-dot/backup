# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""USGS Earth Explorer provider adapter.

Provides search and download via the USGS M2M API and EarthExplorer.
Supports Landsat, MODIS, and other USGS datasets.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urljoin

import httpx

from sen_isp.config.settings import ProviderCredentials
from sen_isp.core.models import (
    DataAsset,
    ProviderName,
    SearchRequest,
    SearchResult,
)
from sen_isp.providers.base import BaseProvider

logger = logging.getLogger(__name__)

USGS_API_URL = "https://m2m.cr.usgs.gov/api/api/json/stable"
USGS_DATASETS = {
    "landsat-8-c2l2-sr": "Landsat 8 Collection 2 Level-2",
    "landsat-9-c2l2-sr": "Landsat 9 Collection 2 Level-2",
    "modis-mod09ga": "MODIS MOD09GA",
}


class USGSProvider(BaseProvider):
    """USGS Earth Explorer provider.

    Uses the Machine-to-Machine (M2M) API for search and download.
    Requires USGS EarthExplorer credentials.
    """

    name = ProviderName.USGS
    requires_auth = True
    supports_pagination = True

    def __init__(self, credentials: ProviderCredentials | None = None) -> None:
        super().__init__(credentials)
        self._api_key: str | None = None

    async def _authenticate(self) -> str:
        """Obtain a USGS M2M API key."""
        if not self.credentials:
            raise PermissionError("USGS requires credentials.")

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{USGS_API_URL}/login",
                json={
                    "username": self.credentials.username,
                    "password": self.credentials.password,
                },
            )
            response.raise_for_status()
            data = response.json()
            if data.get("errorCode"):
                raise PermissionError(
                    f"USGS login failed: {data.get('errorMessage', 'unknown error')}"
                )
            self._api_key = data["data"]
            return self._api_key

    async def _search_impl(self, request: SearchRequest) -> list[SearchResult]:
        """Search USGS catalogue via M2M API."""
        if not self._api_key:
            await self._authenticate()

        # Determine dataset
        dataset_name = (
            request.collections[0] if request.collections else "landsat-9-c2l2-sr"
        )

        # Build spatial filter
        spatial_filter = None
        if request.bbox:
            minx, miny, maxx, maxy = request.bbox
            spatial_filter = {
                "filterType": "mbr",
                "lowerLeft": {"latitude": miny, "longitude": minx},
                "upperRight": {"latitude": maxy, "longitude": maxx},
            }
        elif request.lat and request.lon:
            spatial_filter = {
                "filterType": "mbr",
                "lowerLeft": {
                    "latitude": request.lat - 0.1,
                    "longitude": request.lon - 0.1,
                },
                "upperRight": {
                    "latitude": request.lat + 0.1,
                    "longitude": request.lon + 0.1,
                },
            }

        # Build date filter
        date_filter = None
        if request.start_date or request.end_date:
            date_filter = {
                "start": request.start_date or "2000-01-01",
                "end": request.end_date or "2030-12-31",
            }

        payload: dict[str, Any] = {
            "datasetName": dataset_name,
            "maxResults": request.limit,
            "startingNumber": 1,
            "spatialFilter": spatial_filter,
            "temporalFilter": date_filter,
        }

        headers = {"X-Auth-Token": self._api_key}

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{USGS_API_URL}/scene-search",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()

        if data.get("errorCode"):
            logger.warning(f"USGS search error: {data.get('errorMessage')}")
            return []

        results = []
        for item in data.get("data", {}).get("results", []):
            try:
                result = self._parse_scene(item, dataset_name)
                if self._passes_filters(result, request):
                    results.append(result)
            except Exception as e:
                logger.warning(f"Failed to parse USGS scene: {e}")
                continue

        logger.info(f"USGS: found {len(results)} results")
        return results

    def _parse_scene(
        self, item: dict[str, Any], dataset_name: str
    ) -> SearchResult:
        """Parse a USGS scene into a SearchResult."""
        # Parse acquisition date
        acq_date_str = item.get("acquisitionDate", "")
        try:
            acq_date = datetime.strptime(acq_date_str, "%Y-%m-%d").replace(
                tzinfo=timezone.utc
            )
        except (ValueError, TypeError):
            acq_date = datetime.now(timezone.utc)

        # Parse cloud cover
        cloud_cover = None
        for metadata in item.get("metadata", []):
            if metadata.get("fieldName", "").lower() == "cloud cover":
                try:
                    cloud_cover = float(metadata.get("value", 0))
                except (ValueError, TypeError):
                    pass
                break

        # Parse bounding box from spatial coordinates
        bbox = None
        footprint = None
        spatial_bounds = item.get("spatialBounds", {})
        if spatial_bounds:
            bbox = (
                spatial_bounds.get("minX", 0),
                spatial_bounds.get("minY", 0),
                spatial_bounds.get("maxX", 0),
                spatial_bounds.get("maxY", 0),
            )
            footprint = {
                "type": "Polygon",
                "coordinates": [
                    [
                        [bbox[0], bbox[1]],
                        [bbox[2], bbox[1]],
                        [bbox[2], bbox[3]],
                        [bbox[0], bbox[3]],
                        [bbox[0], bbox[1]],
                    ]
                ],
            }

        # Build assets
        entity_id = item.get("entityId", "")
        assets = [
            DataAsset(
                url=f"{USGS_API_URL}/download-request",
                name=f"{entity_id}.tar.gz",
                media_type="application/gzip",
                metadata={
                    "entity_id": entity_id,
                    "dataset_name": dataset_name,
                },
            )
        ]

        return SearchResult(
            provider=ProviderName.USGS,
            collection=dataset_name,
            acquisition_date=acq_date,
            cloud_cover_pct=cloud_cover,
            footprint=footprint,
            bbox=bbox,
            assets=assets,
            metadata={
                "entity_id": entity_id,
                "display_id": item.get("displayId", ""),
                "modify_date": item.get("modifyDate", ""),
                "raw_metadata": item.get("metadata", []),
            },
        )

    def _passes_filters(
        self, result: SearchResult, request: SearchRequest
    ) -> bool:
        """Apply client-side filters."""
        if request.cloud_cover_max is not None:
            if result.cloud_cover_pct is not None:
                if result.cloud_cover_pct > request.cloud_cover_max:
                    return False
        return True

    async def _download_impl(
        self, result: SearchResult, output_dir: str
    ) -> str | None:
        """Request a download from USGS and retrieve the file."""
        import asyncio
        from pathlib import Path

        if not self._api_key:
            await self._authenticate()

        if not result.assets:
            return None

        entity_id = result.metadata.get("entity_id", "")
        dataset_name = result.assets[0].metadata.get("dataset_name", "")

        # Request download URL
        headers = {"X-Auth-Token": self._api_key}

        async with httpx.AsyncClient(timeout=120.0) as client:
            # Get download options
            response = await client.post(
                f"{USGS_API_URL}/download-options",
                json={
                    "datasetName": dataset_name,
                    "entityIds": [entity_id],
                },
                headers=headers,
            )
            response.raise_for_status()
            download_data = response.json()

            if download_data.get("errorCode"):
                logger.warning(
                    f"Download options error: {download_data.get('errorMessage')}"
                )
                return None

            # Find the first available download
            download_options = download_data.get("data", [])
            if not download_options:
                logger.warning(f"No download options for {entity_id}")
                return None

            download_id = download_options[0].get("id")

            # Request download URL
            response = await client.post(
                f"{USGS_API_URL}/download-request",
                json={
                    "downloads": [
                        {"entityId": entity_id, "productId": download_id}
                    ]
                },
                headers=headers,
            )
            response.raise_for_status()

            download_response = response.json()
            if download_response.get("errorCode"):
                logger.warning(
                    f"Download request error: {download_response.get('errorMessage')}"
                )
                return None

            # Extract download URL
            prepped_downloads = download_response.get("data", {}).get(
                "preppedDownloads", []
            )
            if not prepped_downloads:
                logger.warning(f"No prepped downloads for {entity_id}")
                return None

            download_url = prepped_downloads[0].get("url")

        if not download_url:
            return None

        # Download the file
        output_path = Path(output_dir) / f"{entity_id}.tar.gz"
        output_path.parent.mkdir(parents=True, exist_ok=True)

        async with httpx.AsyncClient(timeout=300.0) as client:
            async with client.stream("GET", download_url) as response:
                response.raise_for_status()
                with open(output_path, "wb") as f:
                    async for chunk in response.aiter_bytes(chunk_size=8192):
                        f.write(chunk)

        logger.info(f"Downloaded: {output_path}")
        return str(output_path)
