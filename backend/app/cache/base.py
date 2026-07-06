from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class CacheRepository(ABC, Generic[T]):
    """キャッシュの抽象インターフェース。

    実装(MemoryCache等)を差し替えられるように、Serviceはこの抽象に依存する。
    将来 Redis や SQLite ベースの実装へ交換しても、呼び出し側は変更不要。
    """

    @abstractmethod
    def get(self, key: str) -> T | None:
        """キーに対応する値を返す。無い/期限切れなら None。"""

    @abstractmethod
    def set(self, key: str, value: T) -> None:
        """値を保存する（TTLは実装側が管理する）。"""
