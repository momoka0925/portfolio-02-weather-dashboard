import logging
from typing import Any

from app.cache.base import CacheRepository
from app.core.weather_codes import weather_text
from app.schemas.weather import City, CurrentWeather, DailyForecast, WeatherResponse
from app.services.external.open_meteo import OpenMeteoClient

logger = logging.getLogger(__name__)


class CityNotFoundError(Exception):
    """指定された都市が見つからなかったことを表す。"""

    def __init__(self, city: str) -> None:
        self.city = city
        super().__init__(city)


class WeatherService:
    """天気取得のビジネスロジック。

    キャッシュ確認 → 外部API呼び出し → DTO整形 → キャッシュ保存、の流れを担う。
    キャッシュは抽象(CacheRepository)に依存し、実装差し替えが可能。
    """

    def __init__(
        self,
        client: OpenMeteoClient,
        cache: CacheRepository[WeatherResponse],
    ) -> None:
        self._client = client
        self._cache = cache

    async def get_weather(self, city: str) -> WeatherResponse:
        normalized = city.strip()
        cache_key = normalized.lower()

        cached = self._cache.get(cache_key)
        if cached is not None:
            logger.info("weather cache hit: city=%s", normalized)
            return cached

        logger.info("weather cache miss: city=%s", normalized)

        geo = await self._client.geocode(normalized)
        if geo is None:
            logger.info("city not found: city=%s", normalized)
            raise CityNotFoundError(normalized)

        raw = await self._client.forecast(geo["latitude"], geo["longitude"])
        result = self._to_dto(geo, raw)

        self._cache.set(cache_key, result)
        logger.info("weather fetched and cached: city=%s", result.city.name)
        return result

    def _to_dto(self, geo: dict[str, Any], raw: dict[str, Any]) -> WeatherResponse:
        """Open-Meteoの生JSONを WeatherResponse(DTO) へ整形する。"""
        current = raw["current"]
        daily = raw["daily"]

        daily_forecasts = [
            DailyForecast(
                date=date,
                weather_code=code,
                weather_text=weather_text(code),
                temp_max=tmax,
                temp_min=tmin,
            )
            for date, code, tmax, tmin in zip(
                daily["time"],
                daily["weather_code"],
                daily["temperature_2m_max"],
                daily["temperature_2m_min"],
                strict=True,
            )
        ]

        return WeatherResponse(
            city=City(
                name=geo["name"],
                country=geo.get("country"),
                latitude=geo["latitude"],
                longitude=geo["longitude"],
            ),
            current=CurrentWeather(
                temperature=current["temperature_2m"],
                weather_code=current["weather_code"],
                weather_text=weather_text(current["weather_code"]),
                wind_speed=current["wind_speed_10m"],
                time=current["time"],
            ),
            daily=daily_forecasts,
        )
