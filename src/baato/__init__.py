from importlib.metadata import PackageNotFoundError, version

from .client import AsyncBaatoClient, BaatoApi, BaatoClient
from .exceptions import (
    BaatoAPIError,
    BaatoAuthError,
    BaatoError,
    BaatoNetworkError,
    InvalidConfig,
    InvalidConfigError,
    InvalidParams,
    InvalidParamsError,
)
from .types import BaatoResponse, Point, TravelMode

try:
    __version__ = version("baato")
except PackageNotFoundError:
    __version__ = "2.0.0"

__all__ = (
    "AsyncBaatoClient",
    "BaatoAPIError",
    "BaatoApi",
    "BaatoAuthError",
    "BaatoClient",
    "BaatoError",
    "BaatoNetworkError",
    "BaatoResponse",
    "InvalidConfig",
    "InvalidConfigError",
    "InvalidParams",
    "InvalidParamsError",
    "Point",
    "TravelMode",
    "__version__",
)
