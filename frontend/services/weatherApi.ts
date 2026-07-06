import { apiFetch } from "@/services/api";
import type { WeatherResponse } from "@/types/weather";

export const weatherApi = {
  getByCity: (city: string) =>
    apiFetch<WeatherResponse>(`/weather?city=${encodeURIComponent(city)}`),
};
