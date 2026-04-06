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

            user_key = f"user_attempts:{quiz_attempt.user_id}"
            company_key = f"company_attempts:{quiz_attempt.company_id}"
            quiz_key = f"quiz_attempts:{quiz_attempt.quiz_id}"

            await self.redis.sadd(user_key, quiz_attempt.id)
            await self.redis.expire(user_key, self.ttl)

            await self.redis.sadd(company_key, quiz_attempt.id)
            await self.redis.expire(company_key, self.ttl)

            await self.redis.sadd(quiz_key, quiz_attempt.id)
            await self.redis.expire(quiz_key, self.ttl)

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

    async def get_attempts_by_user(self, user_id: int) -> list[QuizAttemptResponse]:
        attempts = []
        cache_key = f"user_attempts:{user_id}"

        try:
            ids = await self.redis.smembers(cache_key)
        except Exception as e:
            logger.error(f"Cache retrieval error: {e}")
            raise RedisError(message=str(e))

        if not ids:
            logger.info(f"Cache MISS for key: {cache_key}")
            return []

        for attempt_id in ids:
            try:
                quiz_attempt = await self.get_quiz_attempt(attempt_id=int(attempt_id))
                logger.info(f"Cache HIT for key: {cache_key}")
                attempts.append(quiz_attempt)
            except RedisCacheNotFoundError:
                continue

        return attempts

    async def get_attempts_by_user_and_company(
        self, user_id: int, company_id: int
    ) -> list[QuizAttemptResponse]:
        attempts = []
        user_key = f"user_attempts:{user_id}"
        company_key = f"company_attempts:{company_id}"

        try:
            ids = await self.redis.sinter(user_key, company_key)
        except Exception as e:
            logger.error(f"Cache retrieval error: {e}")
            raise RedisError(message=str(e))

        if not ids:
            logger.info(f"Cache MISS for keys: {user_key}, {company_key}")
            return []

        for attempt_id in ids:
            try:
                quiz_attempt = await self.get_quiz_attempt(attempt_id=int(attempt_id))
                logger.info(f"Cache HIT for keys: {user_key}, {company_key}")
                attempts.append(quiz_attempt)
            except RedisCacheNotFoundError:
                continue

        return attempts

    async def get_attempts_by_company(
        self, company_id: int
    ) -> list[QuizAttemptResponse]:
        attempts = []
        cache_key = f"company_attempts:{company_id}"

        try:
            ids = await self.redis.smembers(cache_key)
        except Exception as e:
            logger.error(f"Cache retrieval error: {e}")
            raise RedisError(message=str(e))

        if not ids:
            logger.info(f"Cache MISS for key: {cache_key}")
            return []

        for attempt_id in ids:
            try:
                quiz_attempt = await self.get_quiz_attempt(attempt_id=int(attempt_id))
                logger.info(f"Cache HIT for key: {cache_key}")
                attempts.append(quiz_attempt)
            except RedisCacheNotFoundError:
                continue

        return attempts

    async def get_attempts_by_quiz_and_company(
        self, quiz_id: int, company_id: int
    ) -> list[QuizAttemptResponse]:
        attempts = []
        quiz_key = f"quiz_attempts:{quiz_id}"
        company_key = f"company_attempts:{company_id}"

        try:
            ids = await self.redis.sinter(quiz_key, company_key)
        except Exception as e:
            logger.error(f"Cache retrieval error: {e}")
            raise RedisError(message=str(e))

        if not ids:
            logger.info(f"Cache MISS for keys: {quiz_key}, {company_id}")
            return []

        for attempt_id in ids:
            try:
                quiz_attempt = await self.get_quiz_attempt(attempt_id=int(attempt_id))
                logger.info(f"Cache HIT for keys: {quiz_key}, {company_id}")
                attempts.append(quiz_attempt)
            except RedisCacheNotFoundError:
                continue

        return attempts
