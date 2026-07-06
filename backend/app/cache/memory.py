import time
from typing import Generic, TypeVar

from app.cache.base import CacheRepository

T = TypeVar("T")


class MemoryCache(CacheRepository[T], Generic[T]):
    """TTL付きのインメモリキャッシュ実装。

    MVP用の軽量実装。単一プロセス前提。将来は同じインターフェースで
    Redis実装(RedisCache)へ差し替えられる。
    """

    def __init__(self, ttl_seconds: int) -> None:
        self._ttl = ttl_seconds
        # key -> (expires_at(epoch秒), value)
        self._store: dict[str, tuple[float, T]] = {}

    def get(self, key: str) -> T | None:
        entry = self._store.get(key)
        if entry is None:
            return None
        expires_at, value = entry
        if time.monotonic() > expires_at:
            # 期限切れは掃除して None を返す
            del self._store[key]
            return None
        return value

    def set(self, key: str, value: T) -> None:
        self._store[key] = (time.monotonic() + self._ttl, value)
