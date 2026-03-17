import logging
from typing import Annotated
from http import HTTPStatus
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.services.auth import AuthService
from app.schemas.token import Token
from app.api.dependencies import get_auth_service

logger = logging.getLogger(__name__)

auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/login", status_code=HTTPStatus.OK, response_model=Token)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: Annotated[AuthService, Depends(get_auth_service)],
):
    token = await service.authenticate_user(
        email=form_data.username, password=form_data.password
    )

    return Token(access_token=token, token_type="bearer")
