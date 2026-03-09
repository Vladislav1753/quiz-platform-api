from fastapi import FastAPI, Depends
from http import HTTPStatus
from app.routers import health_router
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.db.redis import get_redis
import redis
from redis.asyncio import Redis

app = FastAPI()

app.include_router(health_router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/redis/health")
async def redis_health_check(redis_client: Redis = Depends(get_redis)):
    try:
        await redis_client.ping()
        return {
            "status_code": 200,
            "detail": "Redis connection successful",
            "result": "working"
        }
    except redis.exceptions.ConnectionError:
        return {
            "status_code": 503,
            "detail": "Redis connection failed",
            "result": "error"
        }

@app.get("/postgres/health")
async def postgres_health_check(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        return {
            "status_code": 200,
            "detail": "PostgreSQL connection successful",
            "result": "working"
        }
    except Exception as e:
        return {
            "status_code": 503,
            "detail": f"PostgreSQL connection failed: {str(e)}",
            "result": "error"
        }