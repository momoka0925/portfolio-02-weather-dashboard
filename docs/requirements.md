# Project 02: Weather Dashboard — 設計書

## 1. 目的

外部API連携を学ぶ。非同期通信・キャッシュ・エラー処理・環境変数管理を、実務に近い形で経験する。

## 2. 学習テーマ（`# 03_PORTFOLIO_APPS.md`）

- 外部API連携（HTTP）
- 非同期通信（async / await, httpx）
- キャッシュ（同じ都市の連続リクエストで外部APIを叩きすぎない）
- エラー処理（外部API障害・都市が見つからない等）
- 環境変数（APIのベースURL・キャッシュTTLを設定で管理）

## 3. MVP（今回作る範囲）

- 都市名で検索して現在の天気を表示
- 週間予報（数日分）を表示
- 都市が見つからない／通信エラー時に分かりやすく表示

### MVP+（軽量な付加価値・DB不要）

- **最近検索した都市**を `localStorage` に保存してワンクリック再検索（UX配慮の印象付け）

### 発展（さらに後）

- お気に入り都市の保存（SQLite導入）
- 天気アイコン・地図
- 単位切替（℃/℉）

## 4. 技術選定

| 項目 | 採用 | 理由 |
|---|---|---|
| 天気API | **Open-Meteo** | APIキー不要で登録不要。デモが誰でも常に動き、キー漏洩リスクもない。無料・商用可 |
| ジオコーディング | **Open-Meteo Geocoding API** | 都市名→緯度経度の変換。同じくキー不要 |
| 外部HTTP | **httpx (async)** | FastAPIと相性が良く非同期で外部APIを呼べる。タイムアウト・例外処理を実装 |
| キャッシュ | **CacheRepositoryインターフェース + MemoryCache実装** | 実装を差し替え可能にする（将来 Redis / SQLite へ交換できる）。MVPはメモリ実装 |

> APIキー管理の学習は、キーが必須になるAI系プロジェクト（06以降）で行う。

### 設計上のこだわり（実務意識）

1. **キャッシュの抽象化**: `WeatherService` は `CacheRepository`（抽象）に依存し、実体は `MemoryCache`。Project05以降でRedis等へ差し替えられる。
2. **DTOへの変換**: Open-MeteoのJSONをそのまま返さず、自作の `WeatherResponse` DTO（Pydantic）へ整形して返す。外部APIの変更がフロントに波及しない。
3. **詳細なtimeout**: httpxの `Timeout(connect, read, write, pool)` を個別指定する。
4. **INFOログ**: エラーだけでなく「リクエスト受信 / cache hit / cache miss / 外部API呼び出し」も INFO で残す（面接で説明できる運用観点）。

## 5. 画面一覧（フロントエンド）

| 画面 | 内容 |
|---|---|
| トップ（ダッシュボード） | 検索バー・現在の天気カード・週間予報リスト |

MVPは1画面に集約する。

## 6. システム構成

```text
Next.js UI
  │ HTTP (fetch, city名)
FastAPI (api/weather)
  │
Service層 (services/weather_service)
  │   ├─ CacheRepository (抽象) ─ MemoryCache (実装)   ← cache hit/miss
  │   └─ DTO整形 (WeatherResponse)
  │
External層 (services/external/open_meteo)  ← Open-Meteo呼び出し(async, 詳細timeout)
  │
Open-Meteo API（外部: Geocoding + Forecast）
```

外部APIはService層から呼ぶ（`# 02_ARCHITECTURE.md` §13, §14 準拠）。APIルートから直接呼ばない。

### シーケンス（GET /weather?city=Tokyo）

```text
UI → API → Service → Cache: get("Tokyo")
                     Cache -- miss --> Service
Service → External → Geocoding API: "Tokyo" → (lat, lon)
Service → External → Forecast API: (lat, lon) → 生JSON
Service: 生JSON → WeatherResponse(DTO) へ整形
Service → Cache: set("Tokyo", DTO, ttl)
Service → API → UI: {success, data, message}
（次回同一都市は Cache hit で即返す）
```

## 7. API設計（自作バックエンド）

| Method | Path | 説明 |
|---|---|---|
| GET | /weather?city={名前} | 指定都市の現在の天気＋週間予報を取得 |
| GET | /health | ヘルスチェック |

レスポンスは共通形式に統一（`# 02_ARCHITECTURE.md`）：

```json
{
  "success": true,
  "data": {
    "city": { "name": "Tokyo", "country": "Japan", "latitude": 35.68, "longitude": 139.76 },
    "current": { "temperature": 28.3, "weather_code": 1, "weather_text": "晴れ", "wind_speed": 3.2, "time": "2026-07-06T09:00" },
    "daily": [
      { "date": "2026-07-06", "weather_code": 1, "weather_text": "晴れ", "temp_max": 31.0, "temp_min": 24.5 }
    ]
  },
  "message": "Success"
}
```

エラー例：

```json
{ "success": false, "message": "City not found: Tokio" }   // 404
{ "success": false, "message": "天気情報の取得に失敗しました" }  // 502（外部API障害）
```

### バックエンド処理フロー（GET /weather）

1. `city` をバリデーション（空文字禁止）
2. キャッシュに該当都市があればそれを返す（TTL内）
3. なければ Geocoding API で都市名→緯度経度（見つからなければ404）
4. Forecast API で現在＋日別予報を取得（タイムアウト・失敗時は502）
5. レスポンス形式へ整形し、キャッシュへ保存して返す

## 8. データベース設計

**MVPではDBを使用しない**（天気は外部APIから都度取得＋キャッシュ）。
お気に入り機能を発展で追加する際に SQLite + `favorite_cities` テーブルを導入する。

## 9. ディレクトリ構成

```text
portfolio-02-weather-dashboard/
  backend/
    app/
      api/
        weather.py
      core/
        config.py
      cache/
        base.py            # CacheRepository（抽象インターフェース）
        memory.py          # MemoryCache（TTL付きインメモリ実装）
      schemas/
        weather.py         # WeatherResponse等のDTO(Pydantic)
        response.py
      services/
        weather_service.py
        external/
          open_meteo.py    # Open-Meteoクライアント(async, 詳細timeout)
      main.py
    tests/
      test_weather_api.py
      test_weather_service.py
      test_cache.py
    Dockerfile
    requirements.txt
  frontend/
    app/
    components/            # 共通UI
    features/weather/      # SearchBar, CurrentWeather, ForecastList, RecentCities
    hooks/                 # useRecentCities (localStorage)
    services/              # weatherApi.ts, api.ts
    types/                 # weather.ts
    lib/                   # config
  docs/requirements.md
  screenshots/
  .github/workflows/ci.yml
  render.yaml
  README.md / LICENSE / .gitignore / docker-compose.yml
```

## 10. エラーハンドリング方針

- 都市が見つからない → 404 + 分かりやすいメッセージ
- 外部APIのタイムアウト/障害 → 502 + 「取得に失敗しました」（詳細はログへ）
- 外部API呼び出しには timeout を設定し、例外を握りつぶさない（`# 02` §10, §14）

## 11. 完成条件（Definition of Done）

- [ ] 都市検索→現在＋週間予報が表示される
- [ ] キャッシュが効く（連続アクセスで外部APIを叩かない）
- [ ] エラー時に適切なHTTPステータスとメッセージ
- [ ] pytest（API / Service / Cache、外部APIはモック）
- [ ] Ruff / ESLint / build 通過（CI）
- [ ] README（**アーキテクチャ図・シーケンス図**を含む）・スクリーンショット
- [ ] Render + Vercel デプロイ
