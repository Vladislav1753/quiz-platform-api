import redis.asyncio as redis
from app.core.config import redisconfig

redis_client = redis.from_url(redisconfig.redis_url, decode_responses=True)


async def get_redis():
    yield redis_client
