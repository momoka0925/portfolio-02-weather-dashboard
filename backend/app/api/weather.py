import logging

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_weather_service
from app.schemas.response import ApiResponse
from app.schemas.weather import WeatherResponse
from app.services.weather_service import WeatherService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/weather", response_model=ApiResponse[WeatherResponse])
async def get_weather(
    city: str = Query(..., min_length=1, description="都市名"),
    service: WeatherService = Depends(get_weather_service),
) -> ApiResponse[WeatherResponse]:
    logger.info("weather request received: city=%s", city)
    data = await service.get_weather(city)
    return ApiResponse[WeatherResponse](success=True, data=data)
