import httpx
import pytest
import respx

from baato import AsyncBaatoClient, BaatoClient, InvalidParamsError


@respx.mock
def test_search_encodes_params() -> None:
    route = respx.get("https://api.baato.io/api/v1/search").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": [{"name": "Kathmandu"}]})
    )
    with BaatoClient(access_token="tok") as client:
        res = client.search("Patan Durbar Square", lat=27.67, lon=85.32, limit=5, radius=10)

    assert res["status"] == 200
    assert route.called
    request_url = route.calls[0].request.url
    assert request_url.params["key"] == "tok"
    assert request_url.params["q"] == "Patan Durbar Square"
    assert request_url.params["limit"] == "5"
    assert request_url.params["radius"] == "10"


@pytest.mark.parametrize("q", ["", "   "])
def test_search_invalid_query(q: str) -> None:
    with BaatoClient(access_token="tok") as client, pytest.raises(InvalidParamsError):
        client.search(q)


@respx.mock
def test_reverse() -> None:
    route = respx.get("https://api.baato.io/api/v1/reverse").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": []})
    )
    with BaatoClient(access_token="tok") as client:
        res = client.reverse(lat=27.7044, lon=85.3205, radius=1, limit=2)

    assert res["status"] == 200
    params = route.calls[0].request.url.params
    assert params["lat"] == "27.7044"
    assert params["lon"] == "85.3205"
    assert params["radius"] == "1"
    assert params["limit"] == "2"


@respx.mock
def test_places() -> None:
    route = respx.get("https://api.baato.io/api/v1/places").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": [{"placeId": 100006}]})
    )
    with BaatoClient(access_token="tok") as client:
        res = client.places(place_id=100006)

    assert res["status"] == 200
    assert route.calls[0].request.url.params["placeId"] == "100006"


def test_places_invalid_id() -> None:
    with BaatoClient(access_token="tok") as client, pytest.raises(InvalidParamsError):
        client.places("   ")


@respx.mock
def test_near_by() -> None:
    route = respx.get("https://api.baato.io/api/v1/search/nearby").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": []})
    )
    with BaatoClient(access_token="tok") as client:
        res = client.near_by(lat=27.7044, lon=85.3205, type="school", limit=5)

    assert res["status"] == 200
    params = route.calls[0].request.url.params
    assert params["type"] == "school"
    assert params["limit"] == "5"


def test_near_by_invalid_type() -> None:
    with BaatoClient(access_token="tok") as client, pytest.raises(InvalidParamsError):
        client.near_by(lat=27.7044, lon=85.3205, type="")


@respx.mock
def test_direction_with_strings_and_tuples() -> None:
    route = respx.get("https://api.baato.io/api/v1/directions").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": []})
    )
    with BaatoClient(access_token="tok") as client:
        res = client.direction(
            points=["27.71772,85.32784", (27.73449, 85.33714)],
            mode="car",
            alternatives=True,
            instructions=False,
        )

    assert res["status"] == 200
    params = route.calls[0].request.url.params
    assert params["mode"] == "car"
    assert params["alternatives"] == "true"
    assert params["instructions"] == "false"
    assert params.get_list("points[]") == ["27.71772,85.32784", "27.73449,85.33714"]


def test_direction_invalid_params() -> None:
    with BaatoClient(access_token="tok") as client:
        with pytest.raises(InvalidParamsError):
            client.direction(points=[], mode="car")
        with pytest.raises(InvalidParamsError):
            client.direction(points=["27.71,85.32"], mode="")


@respx.mock
async def test_async_endpoints() -> None:
    respx.get("https://api.baato.io/api/v1/search").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": []})
    )
    respx.get("https://api.baato.io/api/v1/reverse").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": []})
    )
    respx.get("https://api.baato.io/api/v1/places").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": []})
    )
    respx.get("https://api.baato.io/api/v1/search/nearby").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": []})
    )
    respx.get("https://api.baato.io/api/v1/directions").mock(
        return_value=httpx.Response(200, json={"status": 200, "data": []})
    )

    async with AsyncBaatoClient(access_token="tok") as client:
        assert (await client.search("kathmandu"))["status"] == 200
        assert (await client.reverse(27.7, 85.3))["status"] == 200
        assert (await client.places(100006))["status"] == 200
        assert (await client.near_by(27.7, 85.3, "cafe"))["status"] == 200
        assert (await client.direction(["27.7,85.3", "27.8,85.4"], "bike"))["status"] == 200
