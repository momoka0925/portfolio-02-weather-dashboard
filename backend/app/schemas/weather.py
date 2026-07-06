from pydantic import BaseModel

# Open-MeteoのJSONをそのまま返さず、これらのDTOへ整形して返す。
# 外部APIのレスポンス形式が変わっても、フロントに影響しないようにするため。


class City(BaseModel):
    name: str
    country: str | None = None
    latitude: float
    longitude: float


class CurrentWeather(BaseModel):
    temperature: float
    weather_code: int
    weather_text: str
    wind_speed: float
    time: str


class DailyForecast(BaseModel):
    date: str
    weather_code: int
    weather_text: str
    temp_max: float
    temp_min: float


class WeatherResponse(BaseModel):
    city: City
    current: CurrentWeather
    daily: list[DailyForecast]
