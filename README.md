# Weather Dashboard

Open-Meteo APIを利用した天気ダッシュボード。FastAPI + Next.js のフルスタック構成。Portfolio Master Plan の Project 02。

**🔗 デモ: https://portfolio-02-weather-dashboard.vercel.app/** ｜ **API: https://portfolio-02-weather-dashboard-api.onrender.com/docs**

## 概要

都市名で検索すると、現在の天気と週間予報を表示します。外部API（Open-Meteo）連携・非同期通信・キャッシュ・エラーハンドリングを実務に近い形で実装したプロジェクトです。

Project 01（CRUD）に対し、本プロジェクトのテーマは **外部API・非同期・キャッシュ** です。

## 使用技術

### バックエンド
- Python 3.12 / FastAPI
- httpx（非同期HTTPクライアント）
- Pydantic v2（DTO）
- pytest / respx（外部APIモック） / Ruff

### フロントエンド
- Next.js (App Router) / React 19
- TypeScript (strict)
- Tailwind CSS

### インフラ / CI
- Docker
- GitHub Actions（Ruff + pytest / ESLint + build）
- Render（API） / Vercel（フロント）

## 機能一覧

- 都市名検索による現在の天気表示
- 週間予報の表示
- 都市が見つからない／通信エラー時の分かりやすい表示
- 最近検索した都市を localStorage に保存しワンクリック再検索

## アーキテクチャ

```text
┌──────────────┐
│  Next.js UI  │
└──────┬───────┘
       │ HTTP (city名)
┌──────▼───────────────────────────┐
│  FastAPI (api/weather)            │
├───────────────────────────────────┤
│  WeatherService                   │
│   ├─ CacheRepository (抽象)        │
│   │     └─ MemoryCache (実装)      │
│   └─ DTO整形 (WeatherResponse)     │
├───────────────────────────────────┤
│  External (open_meteo, async)     │
└──────┬────────────────────────────┘
       │ HTTPS (timeout: connect/read/write/pool)
┌──────▼───────────────────────────┐
│  Open-Meteo API                   │
│   (Geocoding + Forecast)          │
└───────────────────────────────────┘
```

キャッシュは抽象インターフェース（`CacheRepository`）に依存させ、将来 Redis 等へ差し替え可能な設計にしています。外部APIのJSONはそのまま返さず、DTO（`WeatherResponse`）へ整形します。

## シーケンス（GET /weather?city=Tokyo）

```text
UI ─→ API ─→ Service ─→ Cache.get("tokyo")
                         └─ hit ─→ 即返す（外部API呼ばない）
                         └─ miss:
Service ─→ External ─→ Geocoding API : "Tokyo" → (lat, lon)   ※無ければ 404
Service ─→ External ─→ Forecast API  : (lat, lon) → 生JSON     ※失敗は 502
Service : 生JSON → WeatherResponse(DTO) へ整形
Service ─→ Cache.set("tokyo", DTO, ttl)
Service ─→ API ─→ UI : { success, data, message }
```

## セットアップ

### バックエンド

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate  # Windows
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload
```

http://127.0.0.1:8000/docs でSwagger UIから動作確認できます。

### フロントエンド

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

http://localhost:3000 で画面を確認できます（バックエンドを起動しておくこと）。

### テスト

```bash
cd backend
pytest -v
```

外部API（Open-Meteo）は respx でモックしているため、ネットワーク接続なしでテストできます。

## API一覧

| Method | Path | 説明 |
|---|---|---|
| GET | /weather?city={名前} | 指定都市の現在の天気＋週間予報を取得 |
| GET | /health | ヘルスチェック |

レスポンスは共通形式に統一しています。

```json
{
  "success": true,
  "data": { "city": {}, "current": {}, "daily": [] },
  "message": "Success"
}
```

| ステータス | 意味 |
|---|---|
| 200 | 成功 |
| 404 | 都市が見つからない |
| 422 | 入力不正（city未指定など） |
| 502 | 外部API障害 |

## ディレクトリ構成

```text
portfolio-02-weather-dashboard/
  backend/
    app/
      api/          # ルーティング + 依存組み立て(deps)
      core/         # 設定・天気コード対応表
      cache/        # CacheRepository(抽象) + MemoryCache(実装)
      schemas/      # DTO(Pydantic)
      services/
        external/   # Open-Meteoクライアント(async)
        weather_service.py
      main.py
    tests/          # cache / service / api（respxでモック）
  frontend/
    app/
    components/      # 共通UI
    features/weather/# SearchBar, CurrentWeather, ForecastList, RecentCities
    hooks/           # useRecentCities (localStorage)
    services/        # API通信
    types/           # 型定義
    lib/             # 設定
  docs/requirements.md
  render.yaml
```

## スクリーンショット

### 検索結果（現在の天気＋週間予報）
![検索結果](screenshots/02-tokyo.png)

### 最近の検索（localStorage）
![最近の検索](screenshots/03-recent.png)

### 初期状態
![初期状態](screenshots/01-initial.png)

> 上記は本番環境（Vercel + Render）で実際のOpen-Meteoデータを表示した画面です。

## デプロイ

- フロントエンド: Vercel（Root Directory=`frontend`）
- バックエンド: Render（Docker, Free）
- バックエンドは無料枠のため、一定時間アクセスがないとスリープします。初回アクセスは起動に50秒ほどかかる場合があります。

## 今後の改善点

- お気に入り都市の保存（SQLite導入）
- 天気アイコン・地図表示
- 単位切替（℃/℉）
- キャッシュのRedis実装への差し替え（`CacheRepository`を実装するだけで対応可能）
