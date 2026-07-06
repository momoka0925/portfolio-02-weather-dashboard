"use client";

import { useState } from "react";

import { weatherApi } from "@/services/weatherApi";
import { useRecentCities } from "@/hooks/useRecentCities";
import type { WeatherResponse } from "@/types/weather";

import { CurrentWeatherCard } from "./CurrentWeatherCard";
import { ForecastList } from "./ForecastList";
import { RecentCities } from "./RecentCities";
import { SearchBar } from "./SearchBar";

export function WeatherDashboard() {
  const [weather, setWeather] = useState<WeatherResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { cities, add } = useRecentCities();

  const search = async (city: string) => {
    setLoading(true);
    setError(null);
    try {
      const data = await weatherApi.getByCity(city);
      setWeather(data);
      add(city);
    } catch (e) {
      setWeather(null);
      setError(e instanceof Error ? e.message : "取得に失敗しました");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <SearchBar onSearch={search} loading={loading} />
      <RecentCities cities={cities} onSelect={search} />

      {error && (
        <p className="rounded-md bg-red-50 px-4 py-3 text-sm text-red-600">{error}</p>
      )}

      {loading && (
        <p className="text-center text-sm text-gray-500">読み込み中...</p>
      )}

      {!loading && !error && !weather && (
        <p className="text-center text-sm text-gray-500">
          都市名を検索すると、現在の天気と週間予報が表示されます。
        </p>
      )}

      {weather && !loading && (
        <div className="space-y-4">
          <CurrentWeatherCard city={weather.city} current={weather.current} />
          <ForecastList daily={weather.daily} />
        </div>
      )}
    </div>
  );
}
