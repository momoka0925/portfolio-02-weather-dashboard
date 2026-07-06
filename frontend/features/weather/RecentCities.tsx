"use client";

interface RecentCitiesProps {
  cities: string[];
  onSelect: (city: string) => void;
}

export function RecentCities({ cities, onSelect }: RecentCitiesProps) {
  if (cities.length === 0) return null;

  return (
    <div className="flex flex-wrap items-center gap-2">
      <span className="text-xs text-gray-500">最近の検索:</span>
      {cities.map((city) => (
        <button
          key={city}
          onClick={() => onSelect(city)}
          className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-700 transition-colors hover:bg-gray-200"
        >
          {city}
        </button>
      ))}
    </div>
  );
}
