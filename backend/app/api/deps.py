from functools import lru_cache

from app.cache.memory import MemoryCache
from app.core.config import settings
from app.schemas.weather import WeatherResponse
from app.services.external.open_meteo import OpenMeteoClient
from app.services.weather_service import WeatherService


# キャッシュはプロセス内で共有したいのでシングルトンにする
@lru_cache
def _cache() -> MemoryCache[WeatherResponse]:
    return MemoryCache[WeatherResponse](ttl_seconds=settings.cache_ttl_seconds)


def get_weather_service() -> WeatherService:
    """WeatherServiceを組み立てて返す（FastAPIの依存性注入で利用）。"""
    return WeatherService(client=OpenMeteoClient(), cache=_cache())
