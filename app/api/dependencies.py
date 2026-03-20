from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.repository.user import UserRepository
from app.services.user import UserService


def get_repo(session: Annotated[AsyncSession, Depends(get_db)]) -> UserRepository:
    return UserRepository(session)


def get_service(repo: Annotated[UserRepository, Depends(get_repo)]) -> UserService:
    return UserService(repo)
