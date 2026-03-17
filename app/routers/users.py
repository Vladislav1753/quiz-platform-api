import logging
from typing import Annotated
from http import HTTPStatus
from fastapi import APIRouter, Depends, Response

from app.schemas.user import SignUp, UsersDetail, UserUpdate
from app.services.user import UserService
from app.api.dependencies import get_service
from app.api.dependencies import get_current_user

logger = logging.getLogger(__name__)

users_router = APIRouter(prefix="/users", tags=["users"])


@users_router.post("", status_code=HTTPStatus.CREATED, response_model=UsersDetail)
async def create(user: SignUp, service: Annotated[UserService, Depends(get_service)]):
    return await service.create_user(user)


@users_router.get("/me", status_code=HTTPStatus.OK, response_model=UsersDetail)
async def get_me(current_user: Annotated[UsersDetail, Depends(get_current_user)]):
    return current_user


@users_router.get("/{user_id}", status_code=HTTPStatus.OK, response_model=UsersDetail)
async def get(user_id: int, service: Annotated[UserService, Depends(get_service)]):
    return await service.get_user_by_id(user_id)


@users_router.get("/", status_code=HTTPStatus.OK, response_model=list[UsersDetail])
async def get_all(
    service: Annotated[UserService, Depends(get_service)],
    skip: int = 0,
    limit: int = 10,
):
    return await service.get_users(skip=skip, limit=limit)


@users_router.patch("/{user_id}", status_code=HTTPStatus.OK, response_model=UsersDetail)
async def update(
    user_id: int,
    user_in: UserUpdate,
    service: Annotated[UserService, Depends(get_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    return await service.update_user(user_id, user_in, current_user.id)


@users_router.delete("/{user_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete(
    user_id: int,
    service: Annotated[UserService, Depends(get_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    await service.delete_user(user_id, current_user.id)
    return Response(status_code=HTTPStatus.NO_CONTENT)
