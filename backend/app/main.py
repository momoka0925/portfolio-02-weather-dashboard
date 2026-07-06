import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.weather import router as weather_router
from app.core.config import settings
from app.schemas.response import ApiResponse
from app.services.external.open_meteo import WeatherApiError
from app.services.weather_service import CityNotFoundError

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Weather Dashboard API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(weather_router)


@app.exception_handler(CityNotFoundError)
def city_not_found_handler(request: Request, exc: CityNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content=ApiResponse(success=False, message=f"City not found: {exc.city}").model_dump(),
    )


@app.exception_handler(WeatherApiError)
def weather_api_error_handler(request: Request, exc: WeatherApiError) -> JSONResponse:
    # 詳細はログに出し、利用者へは分かりやすいメッセージのみ返す
    return JSONResponse(
        status_code=502,
        content=ApiResponse(success=False, message="天気情報の取得に失敗しました").model_dump(),
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
