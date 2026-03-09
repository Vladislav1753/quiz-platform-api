from fastapi import FastAPI
from http import HTTPStatus
from app.routers import health_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.include_router(health_router)

origins=[
    "http://localhost",
    "http://localhost:8000",
    "https://localhost:8000",
    "http://localhost:8080",
    "https://localhost:8080",
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)