from collections.abc import Mapping, Sequence
from typing import Any
from urllib.parse import urlparse

import httpx

from .exceptions import (
    BaatoAPIError,
    BaatoAuthError,
    InvalidConfigError,
    InvalidParamsError,
)
from .types import BaatoResponse, Point, QueryParams, QueryParamValue, TravelMode

DEFAULT_ENDPOINT = "https://api.baato.io/api"
DEFAULT_VERSION = "v1"
DEFAULT_TIMEOUT = 10.0
SUPPORTED_VERSIONS = frozenset({"v1"})


def _validate_access_token(access_token: str) -> str:
    if not isinstance(access_token, str) or not access_token.strip():
        raise InvalidConfigError("access_token must be a non-empty string")
    return access_token


def _validate_endpoint(endpoint: str) -> str:
    if not isinstance(endpoint, str) or not endpoint.strip():
        raise InvalidConfigError(f"Endpoint is invalid: {endpoint!r}")
    parsed = urlparse(endpoint)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise InvalidConfigError(f"Endpoint is invalid: {endpoint!r}")
    return endpoint.rstrip("/")


def _validate_version(version: str) -> str:
    if version not in SUPPORTED_VERSIONS:
        raise InvalidConfigError(f"Version is invalid: {version!r}")
    return version


def _validate_timeout(timeout: float) -> float:
    if timeout <= 0:
        raise InvalidConfigError(f"Timeout must be positive, got {timeout!r}")
    return float(timeout)


def _format_value(value: Any) -> QueryParamValue:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (str, int, float)):
        return value
    return str(value)


def _format_point(point: Point) -> str:
    if isinstance(point, tuple):
        if len(point) != 2:
            raise InvalidParamsError(f"Point tuple must have 2 elements (lat, lon), got {point!r}")
        return f"{point[0]},{point[1]}"
    if isinstance(point, str) and point.strip():
        return point
    raise InvalidParamsError(f"Invalid point: {point!r}")


class _BaseBaatoClient:
    """Shared configuration, parameter building, and response handling for Baato clients."""

    def __init__(
        self,
        access_token: str,
        *,
        endpoint: str = DEFAULT_ENDPOINT,
        version: str = DEFAULT_VERSION,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self.access_token = _validate_access_token(access_token)
        self.endpoint = _validate_endpoint(endpoint)
        self.version = _validate_version(version)
        self.timeout = _validate_timeout(timeout)
        self.base_url = f"{self.endpoint}/{self.version}/"

    def _build_params(
        self,
        required: Mapping[str, Any],
        optional: Mapping[str, Any],
        extra: Mapping[str, Any],
    ) -> QueryParams:
        params: QueryParams = [("key", self.access_token)]
        for key, value in required.items():
            params.append((key, _format_value(value)))
        for key, value in optional.items():
            if value is not None:
                params.append((key, _format_value(value)))
        for key, value in extra.items():
            if value is not None:
                params.append((key, _format_value(value)))
        return params

    def _build_search_params(
        self,
        q: str,
        *,
        lat: float | None = None,
        lon: float | None = None,
        type: str | None = None,
        radius: int | None = None,
        limit: int | None = None,
        extra: Mapping[str, Any] | None = None,
    ) -> QueryParams:
        if not isinstance(q, str) or not q.strip():
            raise InvalidParamsError("q parameter must be provided for search request")
        return self._build_params(
            {"q": q},
            {"lat": lat, "lon": lon, "type": type, "radius": radius, "limit": limit},
            extra or {},
        )

    def _build_reverse_params(
        self,
        lat: float,
        lon: float,
        *,
        radius: int | None = None,
        limit: int | None = None,
        extra: Mapping[str, Any] | None = None,
    ) -> QueryParams:
        if lat is None or lon is None:
            raise InvalidParamsError("lat and lon parameters must be provided for reverse request")
        return self._build_params(
            {"lat": lat, "lon": lon},
            {"radius": radius, "limit": limit},
            extra or {},
        )

    def _build_places_params(
        self,
        place_id: int | str,
        *,
        extra: Mapping[str, Any] | None = None,
    ) -> QueryParams:
        if place_id is None or (isinstance(place_id, str) and not place_id.strip()):
            raise InvalidParamsError("place_id parameter must be provided for places request")
        return self._build_params({"placeId": place_id}, {}, extra or {})

    def _build_near_by_params(
        self,
        lat: float,
        lon: float,
        type: str,
        *,
        radius: int | None = None,
        limit: int | None = None,
        extra: Mapping[str, Any] | None = None,
    ) -> QueryParams:
        if lat is None or lon is None or not isinstance(type, str) or not type.strip():
            raise InvalidParamsError(
                "lat, lon, and type parameters must be provided for near_by request"
            )
        return self._build_params(
            {"lat": lat, "lon": lon, "type": type},
            {"radius": radius, "limit": limit},
            extra or {},
        )

    def _build_direction_params(
        self,
        points: Sequence[Point],
        mode: TravelMode | str,
        *,
        alternatives: bool | None = None,
        instructions: bool | None = None,
        extra: Mapping[str, Any] | None = None,
    ) -> QueryParams:
        if not points or not isinstance(mode, str) or not mode.strip():
            raise InvalidParamsError(
                "points and mode parameters must be provided for direction request"
            )
        params = self._build_params(
            {"mode": mode},
            {"alternatives": alternatives, "instructions": instructions},
            extra or {},
        )
        for point in points:
            params.append(("points[]", _format_point(point)))
        return params

    @staticmethod
    def _handle_response(response: httpx.Response) -> BaatoResponse:
        try:
            payload: Any = response.json()
        except ValueError as err:
            if response.is_error:
                msg = response.text or response.reason_phrase
                raise BaatoAPIError(response.status_code, msg) from err
            raise BaatoAPIError(
                response.status_code, "Invalid JSON response from Baato API"
            ) from err

        if not isinstance(payload, dict):
            if response.is_error:
                raise BaatoAPIError(
                    response.status_code, response.reason_phrase, payload=payload
                )
            raise BaatoAPIError(
                response.status_code, "Unexpected non-object JSON response", payload=payload
            )

        status_code = response.status_code
        api_status = payload.get("status")
        effective_status: int = (
            api_status if isinstance(api_status, int) and api_status >= 400 else status_code
        )

        if effective_status in (401, 403):
            message = str(payload.get("message") or response.reason_phrase or "Unauthorized")
            raise BaatoAuthError(effective_status, message, payload=payload)

        if response.is_error or (isinstance(api_status, int) and api_status >= 400):
            message = str(payload.get("message") or response.reason_phrase or "Request failed")
            raise BaatoAPIError(effective_status, message, payload=payload)

        return payload
