from fastapi import FastAPI
from http import HTTPStatus
from app.routers import health_router
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

app = FastAPI()

app.include_router(health_router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
