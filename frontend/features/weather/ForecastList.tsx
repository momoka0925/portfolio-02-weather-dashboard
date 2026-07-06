import type { DailyForecast } from "@/types/weather";

interface ForecastListProps {
  daily: DailyForecast[];
}

// YYYY-MM-DD を「M/D(曜)」表記へ
function formatDate(dateStr: string): string {
  const d = new Date(dateStr);
  const weekday = ["日", "月", "火", "水", "木", "金", "土"][d.getDay()];
  return `${d.getMonth() + 1}/${d.getDate()}(${weekday})`;
}

export function ForecastList({ daily }: ForecastListProps) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-4">
      <h3 className="mb-3 text-sm font-semibold text-gray-700">週間予報</h3>
      <ul className="divide-y divide-gray-100">
        {daily.map((day) => (
          <li key={day.date} className="flex items-center justify-between py-2">
            <span className="w-20 text-sm text-gray-600">{formatDate(day.date)}</span>
            <span className="flex-1 text-sm text-gray-700">{day.weather_text}</span>
            <span className="text-sm text-gray-900">
              <span className="font-medium">{Math.round(day.temp_max)}°</span>
              <span className="mx-1 text-gray-400">/</span>
              <span className="text-gray-500">{Math.round(day.temp_min)}°</span>
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
