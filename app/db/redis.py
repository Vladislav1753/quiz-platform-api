import redis.asyncio as redis
from app.core.config import settings

REDIS_URL = f"redis://{settings.redis_host}:{settings.redis_port}/0"

redis_client = redis.from_url(REDIS_URL, decode_responses=True)


async def get_redis():
    yield redis_client
