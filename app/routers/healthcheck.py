from fastapi import APIRouter, Depends
from http import HTTPStatus
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.redis import get_redis
import redis
from redis.asyncio import Redis

health_router = APIRouter(prefix="/healthcheck", tags=["healthcheck"])


@health_router.get("")
def health_check():
    return {"status_code": HTTPStatus.OK, "detail": "ok", "result": "working"}


@health_router.get("/redis")
async def redis_health_check(redis_client: Redis = Depends(get_redis)):
    try:
        await redis_client.ping()
        return {
            "status_code": HTTPStatus.OK,
            "detail": "Redis connection successful",
            "result": "working",
        }
    except redis.exceptions.ConnectionError:
        return {
            "status_code": HTTPStatus.SERVICE_UNAVAILABLE,
            "detail": "Redis connection failed",
            "result": "error",
        }


@health_router.get("/postgres")
async def postgres_health_check(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        return {
            "status_code": HTTPStatus.OK,
            "detail": "PostgreSQL connection successful",
            "result": "working",
        }
    except Exception as e:
        return {
            "status_code": HTTPStatus.SERVICE_UNAVAILABLE,
            "detail": f"PostgreSQL connection failed: {str(e)}",
            "result": "error",
        }
