import redis

from .config import settings


def get_cache_client():
    if not settings.redis_enabled:
        return None
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def cache_get(client, key: str):
    if not client:
        return None
    return client.get(key)


def cache_set(client, key: str, value: str, ttl: int):
    if not client:
        return
    client.setex(key, ttl, value)
