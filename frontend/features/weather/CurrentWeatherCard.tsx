import type { City, CurrentWeather } from "@/types/weather";

interface CurrentWeatherCardProps {
  city: City;
  current: CurrentWeather;
}

export function CurrentWeatherCard({ city, current }: CurrentWeatherCardProps) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-6">
      <div className="flex items-baseline justify-between">
        <div>
          <h2 className="text-xl font-bold text-gray-900">{city.name}</h2>
          {city.country && (
            <p className="text-sm text-gray-500">{city.country}</p>
          )}
        </div>
        <p className="text-xs text-gray-400">{current.time}</p>
      </div>

      <div className="mt-4 flex items-center gap-4">
        <p className="text-5xl font-bold text-gray-900">
          {Math.round(current.temperature)}°
        </p>
        <div className="text-sm text-gray-600">
          <p className="font-medium">{current.weather_text}</p>
          <p>風速 {current.wind_speed} m/s</p>
        </div>
      </div>
    </div>
  );
}
