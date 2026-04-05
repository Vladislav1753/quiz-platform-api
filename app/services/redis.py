import logging
import json
from typing import Optional

from redis.asyncio import Redis

from app.core.config import redisconfig
from app.core.exceptions import RedisError, RedisCacheNotFoundError
from app.schemas.quiz_attempt import QuizAttemptResponse

logger = logging.getLogger(__name__)


class RedisService:
    def __init__(
        self,
        redis: Redis,
        ttl: Optional[int] = redisconfig.redis_ttl,
    ):
        self.redis = redis
        self.ttl = ttl

    async def store_quiz_attempt(self, quiz_attempt: QuizAttemptResponse) -> bool:

        try:
            cache_key = f"quiz_attempt:{quiz_attempt.id}"
            serialized_results = quiz_attempt.model_dump_json()

            await self.redis.setex(cache_key, self.ttl, serialized_results)
            logger.info(f"Cached results for key: {cache_key} (TTL: {self.ttl}s)")
            return True
        except Exception as e:
            logger.error(f"Redis store error: {e}")
            raise RedisError(message=str(e))

    async def get_quiz_attempt(self, attempt_id: int) -> QuizAttemptResponse:
        cache_key = f"quiz_attempt:{attempt_id}"

        try:
            cached_data = await self.redis.get(cache_key)
        except Exception as e:
            logger.error(f"Cache retrieval error: {e}")
            raise RedisError(message=str(e))

        if not cached_data:
            logger.info(f"Cache MISS for key: {cache_key}")
            raise RedisCacheNotFoundError(key=cache_key)

        logger.info(f"Cache HIT for key: {cache_key}")
        return QuizAttemptResponse.model_validate(json.loads(cached_data))
