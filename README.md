# Baato Python Library

[![Baato](https://user-images.githubusercontent.com/24504319/183284839-082b8253-2e75-4487-bcf5-8d1475f2e85f.png)](https://baato.io/)

![Build](https://github.com/baato/python-client/actions/workflows/baato_test.yml/badge.svg)
![Supported](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A modern, typed Python client for the [Baato API](https://baato.io), supporting both synchronous (`BaatoClient`) and asynchronous (`AsyncBaatoClient`) usage.

## Installation

```bash
pip install baato
```

Or with `uv`:

```bash
uv add baato
```

## Supported Services

- [Search API](https://docs.baato.io/#/v1/services/search)
- [Reverse Search API](https://docs.baato.io/#/v1/services/reverse)
- [Places API](https://docs.baato.io/#/v1/services/places)
- [Nearby Places API](https://docs.baato.io/#/v1/services/nearby_places)
- [Directions API](https://docs.baato.io/#/v1/services/directions)

## Usage

### Synchronous Client (`BaatoClient`)

Using `BaatoClient` as a context manager is recommended so the underlying HTTP connection pool is closed cleanly:

```python
from baato import BaatoClient

with BaatoClient(access_token="YOUR_ACCESS_KEY") as client:
    # Search
    results = client.search("kathmandu", limit=5)

    # Reverse geocoding
    address = client.reverse(lat=27.704469, lon=85.320511, radius=1, limit=1)

    # Place details
    place = client.places(place_id=100006)

    # Nearby places
    nearby = client.near_by(lat=27.717245, lon=85.323959, type="school", radius=10, limit=5)

    # Directions (accepts "lat,lon" strings or (lat, lon) tuples)
    route = client.direction(
        points=[(27.71772, 85.32784), (27.73449, 85.33714)],
        mode="car",
        alternatives=True,
        instructions=True,
    )
```

Optional client initialization parameters:

- `endpoint="https://api.baato.io/api"` (default)
- `version="v1"` (default)
- `timeout=10.0` (default, in seconds)

### Asynchronous Client (`AsyncBaatoClient`)

```python
import asyncio
from baato import AsyncBaatoClient

async def main() -> None:
    async with AsyncBaatoClient(access_token="YOUR_ACCESS_KEY") as client:
        results = await client.search("kathmandu")
        print(results["data"])

asyncio.run(main())
```

### Error Handling

All client errors inherit from `BaatoError`:

- `InvalidConfigError`: Invalid `access_token`, `endpoint`, `version`, or `timeout`.
- `InvalidParamsError`: Missing or invalid request parameters.
- `BaatoAuthError`: Authentication/authorization failure (HTTP 401/403).
- `BaatoAPIError`: Other HTTP 4xx/5xx or API error responses (`status_code`, `message`, `payload`).
- `BaatoNetworkError`: Network timeouts or transport-level failures.

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, testing, and pull request guidelines.
