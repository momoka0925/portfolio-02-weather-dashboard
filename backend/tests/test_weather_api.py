import httpx
import respx
from fastapi.testclient import TestClient

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

GEO_RESPONSE = {
    "results": [
        {"name": "東京", "country": "日本", "latitude": 35.6895, "longitude": 139.6917}
    ]
}

FORECAST_RESPONSE = {
    "current": {
        "time": "2026-07-06T09:00",
        "temperature_2m": 28.3,
        "weather_code": 1,
        "wind_speed_10m": 3.2,
    },
    "daily": {
        "time": ["2026-07-06"],
        "weather_code": [1],
        "temperature_2m_max": [31.0],
        "temperature_2m_min": [24.5],
    },
}


def test_health(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


@respx.mock
def test_get_weather_success(client: TestClient) -> None:
    respx.get(GEOCODING_URL).mock(return_value=httpx.Response(200, json=GEO_RESPONSE))
    respx.get(FORECAST_URL).mock(return_value=httpx.Response(200, json=FORECAST_RESPONSE))

    res = client.get("/weather", params={"city": "Tokyo"})

    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert body["data"]["city"]["name"] == "東京"
    assert body["data"]["current"]["weather_text"] == "晴れ"
    assert body["data"]["daily"][0]["temp_max"] == 31.0


@respx.mock
def test_get_weather_city_not_found(client: TestClient) -> None:
    respx.get(GEOCODING_URL).mock(return_value=httpx.Response(200, json={"results": []}))

    res = client.get("/weather", params={"city": "NoSuchCity"})

    assert res.status_code == 404
    body = res.json()
    assert body["success"] is False
    assert "NoSuchCity" in body["message"]


@respx.mock
def test_get_weather_external_error(client: TestClient) -> None:
    respx.get(GEOCODING_URL).mock(return_value=httpx.Response(200, json=GEO_RESPONSE))
    respx.get(FORECAST_URL).mock(return_value=httpx.Response(503))

    res = client.get("/weather", params={"city": "Tokyo"})

    assert res.status_code == 502
    assert res.json()["success"] is False


def test_get_weather_empty_city_returns_422(client: TestClient) -> None:
    # min_length=1 のバリデーションで弾かれる
    res = client.get("/weather", params={"city": ""})
    assert res.status_code == 422
