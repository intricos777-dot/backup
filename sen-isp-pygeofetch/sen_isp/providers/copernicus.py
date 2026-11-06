# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Copernicus Data Space provider adapter.

Provides search and download via the Copernicus Data Space Ecosystem (CDSE)
OData and OpenSearch APIs. Sentinel-1, Sentinel-2, Sentinel-3 data.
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

CDSE_BASE_URL = "https://catalogue.dataspace.copernicus.eu"
CDSE_AUTH_URL = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"


class CopernicusProvider(BaseProvider):
    """Copernicus Data Space Ecosystem provider.

    Supports Sentinel-1 (SAR), Sentinel-2 (optical), Sentinel-3 (ocean/land).
    Uses OAuth2 client credentials for the catalogue API.
    """

    name = ProviderName.COPERNICUS
    requires_auth = True
    supports_pagination = True

    COLLECTION_MAP = {
        "sentinel-1": "S1SIOC",
        "sentinel-2": "S2MSI1C",
        "sentinel-3": "S3OLCI",
    }

    def __init__(self, credentials: ProviderCredentials | None = None) -> None:
        super().__init__(credentials)
        self._access_token: str | None = None

    async def _authenticate(self) -> str:
        """Obtain an OAuth2 access token from CDSE."""
        if not self.credentials:
            raise PermissionError("Copernicus requires credentials.")

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                CDSE_AUTH_URL,
                data={
                    "grant_type": "password",
                    "username": self.credentials.username,
                    "password": self.credentials.password,
                    "client_id": "cdse-public",
                },
            )
            response.raise_for_status()
            data = response.json()
            self._access_token = data["access_token"]
            return self._access_token

    async def _search_impl(self, request: SearchRequest) -> list[SearchResult]:
        """Search Copernicus catalogue via OData API."""
        token = await self._authenticate()

        # Build OData filter
        filters = []
        if request.bbox:
            minx, miny, maxx, maxy = request.bbox
            filters.append(
                f"OData.CSC.Intersects(area=geography'SRID=4326;POLYGON(("
                f"{minx} {miny},{maxx} {miny},{maxx} {maxy},{minx} {maxy},{minx} {miny}))')"
            )
        if request.start_date:
            filters.append(f"ContentStart gt {request.start_date}T00:00:00.000Z")
        if request.end_date:
            filters.append(f"ContentStart lt {request.end_date}T23:59:59.999Z")

        filter_str = " and ".join(filters) if filters else ""

        params: dict[str, Any] = {
            "$filter": filter_str,
            "$top": request.limit,
            "$orderby": "ContentStart desc",
        }

        headers = {"Authorization": f"Bearer {token}"}

        url = urljoin(CDSE_BASE_URL, "/odata/v1/Products")

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(url, params=params, headers=headers)
            response.raise_for_status()
            data = response.json()

        results = []
        for item in data.get("value", []):
            try:
                result = self._parse_item(item)
                if self._passes_filters(result, request):
                    results.append(result)
            except Exception as e:
                logger.warning(f"Failed to parse Copernicus item: {e}")
                continue

        logger.info(f"Copernicus: found {len(results)} results")
        return results

    def _parse_item(self, item: dict[str, Any]) -> SearchResult:
        """Parse a single OData item into a SearchResult."""
        properties = item.get("properties", {})

        # Parse acquisition date
        content_start = item.get("ContentStart", "")
        try:
            acq_date = datetime.fromisoformat(content_start.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            acq_date = datetime.now(timezone.utc)

        # Parse cloud cover (Sentinel-2 specific)
        cloud_cover = None
        if "cloudCover" in (properties or {}):
            cloud_cover = float(properties.get("cloudCover", 0))

        # Build assets
        product_id = item.get("Id", "")
        product_name = item.get("Name", "")
        assets = [
            DataAsset(
                url=f"{CDSE_BASE_URL}/odata/v1/Products({product_id})/$value",
                name=f"{product_name}.zip",
                media_type="application/zip",
                metadata={"product_id": product_id},
            )
        ]

        # Parse footprint from GeoFootprint
        footprint = None
        bbox = None
        geo_footprint = item.get("GeoFootprint")
        if geo_footprint:
            footprint = geo_footprint
            coords = geo_footprint.get("coordinates", [[]])[0]
            if coords:
                xs = [c[0] for c in coords]
                ys = [c[1] for c in coords]
                bbox = (min(xs), min(ys), max(xs), max(ys))

        return SearchResult(
            provider=ProviderName.COPERNICUS,
            collection=properties.get("productType", "unknown"),
            acquisition_date=acq_date,
            cloud_cover_pct=cloud_cover,
            footprint=footprint,
            bbox=bbox,
            assets=assets,
            metadata={
                "product_id": product_id,
                "product_name": product_name,
                "platform": properties.get("platformShortName", ""),
                "instrument": properties.get("instrumentShortName", ""),
                "raw_properties": properties,
            },
        )

    def _passes_filters(
        self, result: SearchResult, request: SearchRequest
    ) -> bool:
        """Apply client-side filters that couldn't go in the OData query."""
        if request.cloud_cover_max is not None:
            if result.cloud_cover_pct is not None:
                if result.cloud_cover_pct > request.cloud_cover_max:
                    return False
        if request.collections:
            collection_lower = result.collection.lower()
            if not any(c.lower() in collection_lower for c in request.collections):
                return False
        return True

    async def _download_impl(
        self, result: SearchResult, output_dir: str
    ) -> str | None:
        """Download a Copernicus product via streaming."""
        import asyncio
        from pathlib import Path

        token = await self._authenticate()

        if not result.assets:
            return None

        asset = result.assets[0]
        output_path = Path(output_dir) / asset.name
        output_path.parent.mkdir(parents=True, exist_ok=True)

        headers = {"Authorization": f"Bearer {token}"}

        async with httpx.AsyncClient(timeout=300.0) as client:
            async with client.stream(
                "GET", asset.url, headers=headers
            ) as response:
                response.raise_for_status()
                with open(output_path, "wb") as f:
                    async for chunk in response.aiter_bytes(chunk_size=8192):
                        f.write(chunk)

        logger.info(f"Downloaded: {output_path}")
        return str(output_path)
