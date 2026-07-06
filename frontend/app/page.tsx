import { WeatherDashboard } from "@/features/weather/WeatherDashboard";

export default function Home() {
  return (
    <main className="mx-auto w-full max-w-xl px-4 py-10">
      <header className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Weather Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          Open-Meteo API を利用した天気ダッシュボード（FastAPI + Next.js）
        </p>
      </header>
      <WeatherDashboard />
    </main>
  );
}
