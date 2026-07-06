from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_weather_service
from app.cache.memory import MemoryCache
from app.main import app
from app.schemas.weather import WeatherResponse
from app.services.external.open_meteo import OpenMeteoClient
from app.services.weather_service import WeatherService


@pytest.fixture
def client() -> Iterator[TestClient]:
    # テストごとに新しいキャッシュを使うServiceへ差し替える（テスト間の汚染を防ぐ）
    def _fresh_service() -> WeatherService:
        return WeatherService(
            client=OpenMeteoClient(),
            cache=MemoryCache[WeatherResponse](ttl_seconds=60),
        )

    app.dependency_overrides[get_weather_service] = _fresh_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
