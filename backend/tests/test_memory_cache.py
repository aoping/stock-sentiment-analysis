import time
from app.cache.memory_cache import MemoryCache


def test_set_and_get():
    cache = MemoryCache()
    cache.set("key1", {"value": 42})
    result = cache.get("key1")
    assert result == {"value": 42}


def test_get_missing_key_returns_none():
    cache = MemoryCache()
    assert cache.get("nonexistent") is None


def test_ttl_expiry():
    cache = MemoryCache(default_ttl=1)
    cache.set("key2", "data")
    assert cache.get("key2") == "data"
    time.sleep(1.1)
    assert cache.get("key2") is None
