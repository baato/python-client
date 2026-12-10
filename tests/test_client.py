import httpx
import pytest
import respx

from baato import (
    AsyncBaatoClient,
    BaatoAPIError,
    BaatoAuthError,
    BaatoClient,
    BaatoNetworkError,
    InvalidConfig,
    InvalidConfigError,
)


def test_client_defaults() -> None:
    with BaatoClient(access_token="test-token") as client:
        assert client.endpoint == "https://api.baato.io/api"
        assert client.version == "v1"
        assert client.base_url == "https://api.baato.io/api/v1/"
        assert client.timeout == 10.0


def test_client_custom_endpoint_strips_trailing_slash() -> None:
    with BaatoClient(access_token="test-token", endpoint="https://example.com/api/") as client:
        assert client.endpoint == "https://example.com/api"
        assert client.base_url == "https://example.com/api/v1/"


@pytest.mark.parametrize("token", ["", "   "])
def test_client_invalid_token(token: str) -> None:
    with pytest.raises(InvalidConfigError):
        BaatoClient(access_token=token)


@pytest.mark.parametrize("endpoint", ["", "not-a-url", "ftp://baato.io", "http://"])
def test_client_invalid_endpoint(endpoint: str) -> None:
    with pytest.raises(InvalidConfig):
        BaatoClient(access_token="test-token", endpoint=endpoint)


def test_client_invalid_version() -> None:
    with pytest.raises(InvalidConfigError):
        BaatoClient(access_token="test-token", version="v2")


def test_client_invalid_timeout() -> None:
    with pytest.raises(InvalidConfigError):
        BaatoClient(access_token="test-token", timeout=0)


@respx.mock
def test_auth_error_on_403_status() -> None:
    respx.get("https://api.baato.io/api/v1/search").mock(
        return_value=httpx.Response(403, json={"status": 403, "message": "Forbidden"})
    )
    with BaatoClient(access_token="bad-token") as client, pytest.raises(BaatoAuthError) as exc:
        client.search("kathmandu")
    assert exc.value.status_code == 403


@respx.mock
def test_api_error_on_500() -> None:
    respx.get("https://api.baato.io/api/v1/places").mock(
        return_value=httpx.Response(500, json={"status": 500, "message": "Internal error"})
    )
    with BaatoClient(access_token="test-token") as client, pytest.raises(BaatoAPIError) as exc:
        client.places(100006)
    assert exc.value.status_code == 500


@respx.mock
def test_api_error_on_invalid_json() -> None:
    respx.get("https://api.baato.io/api/v1/search").mock(
        return_value=httpx.Response(200, text="not-json")
    )
    with BaatoClient(access_token="test-token") as client, pytest.raises(BaatoAPIError):
        client.search("kathmandu")


@respx.mock
def test_network_error_wrapped() -> None:
    respx.get("https://api.baato.io/api/v1/search").mock(
        side_effect=httpx.ConnectTimeout("timed out")
    )
    with BaatoClient(access_token="test-token") as client, pytest.raises(BaatoNetworkError):
        client.search("kathmandu")


@respx.mock
async def test_async_client_context_manager_and_errors() -> None:
    respx.get("https://api.baato.io/api/v1/search").mock(
        return_value=httpx.Response(401, json={"status": 401, "message": "Unauthorized"})
    )
    async with AsyncBaatoClient(access_token="bad-token") as client:
        with pytest.raises(BaatoAuthError) as exc:
            await client.search("kathmandu")
        assert exc.value.status_code == 401
