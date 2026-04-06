import logging
from typing import Annotated
from fastapi import APIRouter, Depends

from app.schemas.user import UsersDetail
from app.services.export import ExportService
from app.api.dependencies import get_export_service
from app.api.dependencies import get_current_user

logger = logging.getLogger(__name__)

export_router = APIRouter(prefix="/export", tags=["export"])


@export_router.get(
    "/me/attempts",
    responses={
        200: {"content": {"application/json": {}, "text/csv": {}}},
    },
)
async def get_my_attempts(
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[ExportService, Depends(get_export_service)],
    export_format: str = "json",
):
    return await service.get_my_attempts(
        user_id=current_user.id, export_format=export_format
    )


@export_router.get(
    "/company/{company_id}/user/{user_id}/attempts",
    responses={
        200: {"content": {"application/json": {}, "text/csv": {}}},
    },
)
async def get_user_attempts(
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    user_id: int,
    company_id: int,
    service: Annotated[ExportService, Depends(get_export_service)],
    export_format: str = "json",
):
    return await service.get_user_attempts(
        requester_id=current_user.id,
        user_id=user_id,
        company_id=company_id,
        export_format=export_format,
    )


@export_router.get(
    "/company/{company_id}/quiz/{quiz_id}/attempts",
    responses={
        200: {"content": {"application/json": {}, "text/csv": {}}},
    },
)
async def get_quiz_attempts(
    quiz_id: int,
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[ExportService, Depends(get_export_service)],
    export_format: str = "json",
):
    return await service.get_quiz_attempts(
        requester_id=current_user.id,
        quiz_id=quiz_id,
        company_id=company_id,
        export_format=export_format,
    )


@export_router.get(
    "/company/{company_id}/attempts",
    responses={
        200: {"content": {"application/json": {}, "text/csv": {}}},
    },
)
async def get_company_attempts(
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[ExportService, Depends(get_export_service)],
    export_format: str = "json",
):
    return await service.get_company_attempts(
        requester_id=current_user.id, company_id=company_id, export_format=export_format
    )
