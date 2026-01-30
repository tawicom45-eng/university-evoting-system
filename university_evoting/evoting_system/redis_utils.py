import os
import redis

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")


def get_client():
    return redis.StrictRedis.from_url(REDIS_URL, decode_responses=True)


def rate_limit(key: str, limit: int, ttl: int) -> bool:
    """Increment a bucket with TTL; return False if over limit."""
    r = get_client()
    pipe = r.pipeline()
    pipe.incr(key)
    pipe.expire(key, ttl)
    count, _ = pipe.execute()
    return count <= limit


def acquire_lock(key: str, ttl_ms: int) -> bool:
    r = get_client()
    return bool(r.set(key, "1", nx=True, px=ttl_ms))


def cache_get(key: str):
    return get_client().get(key)


def cache_set(key: str, value, ttl: int):
    get_client().set(key, value, ex=ttl)


def feature_flag(key: str, default=True):
    val = get_client().get(key)
    if val is None:
        return default
    return val.lower() in ("1", "true", "yes", "on")
