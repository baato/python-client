from typing import Any


class BaatoError(Exception):
    """Base exception for all Baato client errors."""


class InvalidConfigError(BaatoError, ValueError):
    """Raised when client configuration is invalid."""


class InvalidParamsError(BaatoError, ValueError):
    """Raised when required request parameters are missing or invalid."""


class BaatoNetworkError(BaatoError):
    """Raised when a network or transport error occurs while calling Baato API."""


class BaatoAPIError(BaatoError):
    """Raised when the Baato API returns an error response."""

    def __init__(self, status_code: int, message: str, payload: Any = None) -> None:
        self.status_code = status_code
        self.message = message
        self.payload = payload
        super().__init__(f"Baato API error ({status_code}): {message}")


class BaatoAuthError(BaatoAPIError):
    """Raised when authentication or authorization fails (HTTP 401/403)."""


# Backwards-compatible aliases
InvalidConfig = InvalidConfigError
InvalidParams = InvalidParamsError
