# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
"""Base provider interface for SEN-ISP satellite data providers."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

from tenacity import retry, stop_after_attempt, wait_exponential

from sen_isp.config.settings import ProviderCredentials, settings

if TYPE_CHECKING:
    from sen_isp.core.models import SearchRequest, SearchResult

logger = logging.getLogger(__name__)


class BaseProvider(ABC):
    """Abstract base class for satellite data providers.

    Each provider must implement search() and download() methods.
    Concrete providers handle provider-specific authentication,
    API quirks, and response parsing.
    """

    name: str = ""
    requires_auth: bool = False
    supports_pagination: bool = False

    def __init__(self, credentials: ProviderCredentials | None = None) -> None:
        self.credentials = credentials
        self._session = None

    @property
    def is_authenticated(self) -> bool:
        """Check if this provider has valid credentials."""
        return self.credentials is not None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=1, max=30),
    )
    async def search(self, request: SearchRequest) -> list[SearchResult]:
        """Search for satellite imagery matching the request.

        Args:
            request: Search parameters

        Returns:
            List of search results
        """
        if self.requires_auth and not self.is_authenticated:
            raise PermissionError(
                f"Provider '{self.name}' requires authentication. "
                f"Add credentials first."
            )
        return await self._search_impl(request)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=1, max=30),
    )
    async def download(
        self, result: SearchResult, output_dir: str
    ) -> str | None:
        """Download a search result to the specified directory.

        Args:
            result: The search result to download
            output_dir: Directory to save the downloaded file

        Returns:
            Path to the downloaded file, or None if download failed
        """
        if self.requires_auth and not self.is_authenticated:
            raise PermissionError(
                f"Provider '{self.name}' requires authentication."
            )
        return await self._download_impl(result, output_dir)

    @abstractmethod
    async def _search_impl(self, request: SearchRequest) -> list[SearchResult]:
        """Provider-specific search implementation."""
        ...

    @abstractmethod
    async def _download_impl(
        self, result: SearchResult, output_dir: str
    ) -> str | None:
        """Provider-specific download implementation."""
        ...

    def _validate_credentials(self) -> bool:
        """Validate that required credential fields are present."""
        if not self.credentials:
            return False
        return True

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(auth={self.is_authenticated})>"
