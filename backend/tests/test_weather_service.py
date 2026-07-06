from typing import Any

import pytest

from app.cache.memory import MemoryCache
from app.schemas.weather import WeatherResponse
from app.services.weather_service import CityNotFoundError, WeatherService

GEO_TOKYO = {
    "name": "東京",
    "country": "日本",
    "latitude": 35.6895,
    "longitude": 139.6917,
}

FORECAST_RAW = {
    "current": {
        "time": "2026-07-06T09:00",
        "temperature_2m": 28.3,
        "weather_code": 1,
        "wind_speed_10m": 3.2,
    },
    "daily": {
        "time": ["2026-07-06", "2026-07-07"],
        "weather_code": [1, 61],
        "temperature_2m_max": [31.0, 29.0],
        "temperature_2m_min": [24.5, 23.0],
    },
}


class FakeClient:
    """テスト用のOpen-Meteoクライアント差し替え。呼び出し回数を数える。"""

    def __init__(self, geo: dict[str, Any] | None) -> None:
        self._geo = geo
        self.geocode_calls = 0
        self.forecast_calls = 0

    async def geocode(self, city: str) -> dict[str, Any] | None:
        self.geocode_calls += 1
        return self._geo

    async def forecast(self, latitude: float, longitude: float) -> dict[str, Any]:
        self.forecast_calls += 1
        return FORECAST_RAW


def _service(client: FakeClient) -> WeatherService:
    return WeatherService(client=client, cache=MemoryCache[WeatherResponse](ttl_seconds=60))


async def test_get_weather_returns_shaped_dto() -> None:
    service = _service(FakeClient(GEO_TOKYO))

    result = await service.get_weather("Tokyo")

    assert result.city.name == "東京"
    assert result.current.temperature == 28.3
    assert result.current.weather_text == "晴れ"
    assert len(result.daily) == 2
    assert result.daily[1].weather_text == "雨（弱）"


async def test_city_not_found_raises() -> None:
    service = _service(FakeClient(None))

    with pytest.raises(CityNotFoundError):
        await service.get_weather("NoSuchCity")


async def test_second_call_uses_cache() -> None:
    client = FakeClient(GEO_TOKYO)
    service = _service(client)

    await service.get_weather("Tokyo")
    await service.get_weather("tokyo")  # 大文字小文字を区別せずキャッシュヒットする

    # 外部APIは初回のみ呼ばれる
    assert client.geocode_calls == 1
    assert client.forecast_calls == 1
