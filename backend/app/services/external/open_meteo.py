import logging
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class WeatherApiError(Exception):
    """外部API（Open-Meteo）の呼び出しに失敗したことを表す。"""


def _timeout() -> httpx.Timeout:
    # connect/read/write/pool を個別に指定する（実務的なタイムアウト設計）
    return httpx.Timeout(
        connect=settings.http_timeout_connect,
        read=settings.http_timeout_read,
        write=settings.http_timeout_write,
        pool=settings.http_timeout_pool,
    )


class OpenMeteoClient:
    """Open-Meteo の Geocoding / Forecast API を呼ぶ薄いクライアント。

    HTTP通信と生JSONの取得のみを担当する（ビジネスロジックはService層）。
    通信・HTTPエラーは WeatherApiError に包んで投げ、例外を握りつぶさない。
    """

    async def _get_json(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        # 接続レベルの一時障害には transport の retries で自動リトライする
        transport = httpx.AsyncHTTPTransport(retries=settings.http_retries)
        try:
            async with httpx.AsyncClient(timeout=_timeout(), transport=transport) as client:
                res = await client.get(url, params=params)
                res.raise_for_status()
                return res.json()
        except httpx.HTTPError as e:
            logger.error("Open-Meteo request failed: url=%s error=%s", url, e)
            raise WeatherApiError(str(e)) from e

    async def geocode(self, city: str) -> dict[str, Any] | None:
        """都市名から先頭候補を返す。見つからなければ None。"""
        data = await self._get_json(
            f"{settings.geocoding_base_url}/search",
            {"name": city, "count": 1, "language": "ja", "format": "json"},
        )
        results = data.get("results")
        if not results:
            return None
        return results[0]

    async def forecast(self, latitude: float, longitude: float) -> dict[str, Any]:
        """緯度経度から現在＋日別予報の生JSONを返す。"""
        return await self._get_json(
            f"{settings.forecast_base_url}/forecast",
            {
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,weather_code,wind_speed_10m",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min",
                "timezone": "auto",
                "forecast_days": 7,
            },
        )
