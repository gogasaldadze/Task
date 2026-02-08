from redis.asyncio.client import Redis


async def allow_request(
    redis: Redis,
    *,
    key: str,
    limit: int,
    window_seconds: int,
) -> tuple[bool, int]:
    count = await redis.incr(key)

    if count == 1:
        await redis.expire(key, window_seconds)

    if count <= limit:
        return True, 0

    ttl = await redis.ttl(key)
    retry_after = ttl if ttl > 0 else window_seconds
    return False, retry_after
