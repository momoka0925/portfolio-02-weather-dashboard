from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # 外部API（Open-Meteo）のベースURL。テストや切替のため環境変数で上書き可能
    geocoding_base_url: str = "https://geocoding-api.open-meteo.com/v1"
    forecast_base_url: str = "https://api.open-meteo.com/v1"

    # フロント(Next.js)からのアクセスを許可するオリジン（カンマ区切り）
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # 天気レスポンスのキャッシュ有効期間（秒）。同一都市への連続アクセスで外部APIを叩きすぎない
    cache_ttl_seconds: int = 600

    # 外部API呼び出しのタイムアウト（秒）。connect/read/write/pool を個別に指定する
    http_timeout_connect: float = 5.0
    http_timeout_read: float = 10.0
    http_timeout_write: float = 5.0
    http_timeout_pool: float = 5.0

    # 接続エラー時のリトライ回数（一時的なネットワーク障害への耐性）
    http_retries: int = 2

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
