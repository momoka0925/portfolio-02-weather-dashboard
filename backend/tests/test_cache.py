import time

from app.cache.memory import MemoryCache


def test_set_and_get_returns_value() -> None:
    cache: MemoryCache[str] = MemoryCache(ttl_seconds=60)
    cache.set("key", "value")
    assert cache.get("key") == "value"


def test_get_missing_key_returns_none() -> None:
    cache: MemoryCache[str] = MemoryCache(ttl_seconds=60)
    assert cache.get("missing") is None


def test_expired_entry_returns_none() -> None:
    cache: MemoryCache[str] = MemoryCache(ttl_seconds=0)
    cache.set("key", "value")
    time.sleep(0.01)
    assert cache.get("key") is None
