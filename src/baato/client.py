from collections.abc import Sequence
from typing import Any

import httpx

from ._base import (
    DEFAULT_ENDPOINT,
    DEFAULT_TIMEOUT,
    DEFAULT_VERSION,
    _BaseBaatoClient,
)
from .exceptions import BaatoNetworkError
from .types import BaatoResponse, Point, QueryParams, TravelMode


class BaatoClient(_BaseBaatoClient):
    """Synchronous client for the Baato Maps API."""

    def __init__(
        self,
        access_token: str,
        *,
        endpoint: str = DEFAULT_ENDPOINT,
        version: str = DEFAULT_VERSION,
        timeout: float = DEFAULT_TIMEOUT,
        http_client: httpx.Client | None = None,
    ) -> None:
        super().__init__(access_token, endpoint=endpoint, version=version, timeout=timeout)
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(base_url=self.base_url, timeout=self.timeout)

    def __enter__(self) -> "BaatoClient":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HTTP client if owned by this instance."""
        if self._owns_client:
            self._client.close()

    def _get(self, path: str, params: QueryParams) -> BaatoResponse:
        try:
            response = self._client.get(path, params=params)
        except httpx.RequestError as err:
            raise BaatoNetworkError(f"Network error calling Baato API ({path}): {err}") from err
        return self._handle_response(response)

    def search(
        self,
        q: str,
        *,
        lat: float | None = None,
        lon: float | None = None,
        type: str | None = None,
        radius: int | None = None,
        limit: int | None = None,
        **extra: Any,
    ) -> BaatoResponse:
        """Search for places and addresses using the Baato Search API."""
        params = self._build_search_params(
            q, lat=lat, lon=lon, type=type, radius=radius, limit=limit, extra=extra
        )
        return self._get("search", params)

    def reverse(
        self,
        lat: float,
        lon: float,
        *,
        radius: int | None = None,
        limit: int | None = None,
        **extra: Any,
    ) -> BaatoResponse:
        """Convert coordinates into human-readable addresses using the Baato Reverse API."""
        params = self._build_reverse_params(lat, lon, radius=radius, limit=limit, extra=extra)
        return self._get("reverse", params)

    def places(self, place_id: int | str, **extra: Any) -> BaatoResponse:
        """Retrieve detailed place metadata by place ID using the Baato Places API."""
        params = self._build_places_params(place_id, extra=extra)
        return self._get("places", params)

    def near_by(
        self,
        lat: float,
        lon: float,
        type: str,
        *,
        radius: int | None = None,
        limit: int | None = None,
        **extra: Any,
    ) -> BaatoResponse:
        """Find nearby places of a given category using the Baato Nearby Places API."""
        params = self._build_near_by_params(lat, lon, type, radius=radius, limit=limit, extra=extra)
        return self._get("search/nearby", params)

    def direction(
        self,
        points: Sequence[Point],
        mode: TravelMode | str,
        *,
        alternatives: bool | None = None,
        instructions: bool | None = None,
        **extra: Any,
    ) -> BaatoResponse:
        """Calculate routes and navigation instructions using the Baato Directions API."""
        params = self._build_direction_params(
            points, mode, alternatives=alternatives, instructions=instructions, extra=extra
        )
        return self._get("directions", params)


class AsyncBaatoClient(_BaseBaatoClient):
    """Asynchronous client for the Baato Maps API."""

    def __init__(
        self,
        access_token: str,
        *,
        endpoint: str = DEFAULT_ENDPOINT,
        version: str = DEFAULT_VERSION,
        timeout: float = DEFAULT_TIMEOUT,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(access_token, endpoint=endpoint, version=version, timeout=timeout)
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(
            base_url=self.base_url, timeout=self.timeout
        )

    async def __aenter__(self) -> "AsyncBaatoClient":
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the underlying async HTTP client if owned by this instance."""
        if self._owns_client:
            await self._client.aclose()

    async def _get(self, path: str, params: QueryParams) -> BaatoResponse:
        try:
            response = await self._client.get(path, params=params)
        except httpx.RequestError as err:
            raise BaatoNetworkError(f"Network error calling Baato API ({path}): {err}") from err
        return self._handle_response(response)

    async def search(
        self,
        q: str,
        *,
        lat: float | None = None,
        lon: float | None = None,
        type: str | None = None,
        radius: int | None = None,
        limit: int | None = None,
        **extra: Any,
    ) -> BaatoResponse:
        """Search for places and addresses using the Baato Search API."""
        params = self._build_search_params(
            q, lat=lat, lon=lon, type=type, radius=radius, limit=limit, extra=extra
        )
        return await self._get("search", params)

    async def reverse(
        self,
        lat: float,
        lon: float,
        *,
        radius: int | None = None,
        limit: int | None = None,
        **extra: Any,
    ) -> BaatoResponse:
        """Convert coordinates into human-readable addresses using the Baato Reverse API."""
        params = self._build_reverse_params(lat, lon, radius=radius, limit=limit, extra=extra)
        return await self._get("reverse", params)

    async def places(self, place_id: int | str, **extra: Any) -> BaatoResponse:
        """Retrieve detailed place metadata by place ID using the Baato Places API."""
        params = self._build_places_params(place_id, extra=extra)
        return await self._get("places", params)

    async def near_by(
        self,
        lat: float,
        lon: float,
        type: str,
        *,
        radius: int | None = None,
        limit: int | None = None,
        **extra: Any,
    ) -> BaatoResponse:
        """Find nearby places of a given category using the Baato Nearby Places API."""
        params = self._build_near_by_params(lat, lon, type, radius=radius, limit=limit, extra=extra)
        return await self._get("search/nearby", params)

    async def direction(
        self,
        points: Sequence[Point],
        mode: TravelMode | str,
        *,
        alternatives: bool | None = None,
        instructions: bool | None = None,
        **extra: Any,
    ) -> BaatoResponse:
        """Calculate routes and navigation instructions using the Baato Directions API."""
        params = self._build_direction_params(
            points, mode, alternatives=alternatives, instructions=instructions, extra=extra
        )
        return await self._get("directions", params)


BaatoApi = BaatoClient
