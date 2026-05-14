import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import (
    health_router,
    users_router,
    auth_router,
    companies_router,
    membership_router,
    quizzes_router,
    questions_router,
    answers_router,
    export_router,
    notification_router,
    import_router,
)
from fastapi.security import HTTPBearer
from app.core.config import settings
from app.core.handlers import setup_exception_handlers
from app.scheduler import scheduler

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(lifespan=lifespan)

security_scheme = HTTPBearer()

setup_exception_handlers(app)
app.include_router(health_router)
app.include_router(users_router)
app.include_router(companies_router)
app.include_router(auth_router)
app.include_router(membership_router)
app.include_router(quizzes_router)
app.include_router(questions_router)
app.include_router(answers_router)
app.include_router(export_router)
app.include_router(import_router)

app.include_router(notification_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.openapi_schema = None
