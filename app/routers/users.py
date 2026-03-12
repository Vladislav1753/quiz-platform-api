import logging
from http import HTTPStatus
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

import redis
from redis.asyncio import Redis

from app.db.database import get_db
from app.db.redis import get_redis
from app.models.user import User
from app.schemas.user import SignUp, UsersDetail, UserRead, UserUpdate
from app.services.user import (
    create_user,
    get_user_by_id,
    get_users,
    update_user,
    delete_user,
)

logger = logging.getLogger(__name__)

users_router = APIRouter(prefix="/users", tags=["users"])


@users_router.post("", status_code=HTTPStatus.CREATED, response_model=UsersDetail)
async def create(user: SignUp, db: AsyncSession = Depends(get_db)):
    try:
        return await create_user(db, user)
    except ValueError as e:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail=str(e))


@users_router.get("/{user_id}", status_code=HTTPStatus.OK, response_model=UsersDetail)
async def get(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="User not found")

    return user


@users_router.get("/", status_code=HTTPStatus.OK, response_model=List[UserRead])
async def list_users(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    users = await get_users(db, skip, limit)

    return users


@users_router.patch("/{user_id}", status_code=HTTPStatus.OK, response_model=UsersDetail)
async def update(user_id: int, user_in: UserUpdate, db: AsyncSession = Depends(get_db)):
    user = await update_user(db, user_id, user_in=user_in)
    if user is None:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="User not found")

    return user


@users_router.delete("/{user_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await delete_user(db, user_id)
    if not result:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="User not found")

    return None
