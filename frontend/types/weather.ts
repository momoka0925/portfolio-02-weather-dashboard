export interface City {
  name: string;
  country: string | null;
  latitude: number;
  longitude: number;
}

export interface CurrentWeather {
  temperature: number;
  weather_code: number;
  weather_text: string;
  wind_speed: number;
  time: string;
}

export interface DailyForecast {
  date: string;
  weather_code: number;
  weather_text: string;
  temp_max: number;
  temp_min: number;
}

export interface WeatherResponse {
  city: City;
  current: CurrentWeather;
  daily: DailyForecast[];
}

// バックエンドの共通レスポンス形式
export interface ApiResponse<T> {
  success: boolean;
  data: T | null;
  message: string;
}
