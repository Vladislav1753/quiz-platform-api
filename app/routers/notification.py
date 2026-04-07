import logging
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends

from app.schemas.notification import NotificationResponse
from app.schemas.user import UsersDetail
from app.services.notification import NotificationService
from app.api.dependencies import get_current_user, get_notification_service

logger = logging.getLogger(__name__)

notification_router = APIRouter(prefix="/notifications", tags=["notifications"])


@notification_router.get(
    "/me",
    status_code=HTTPStatus.OK,
    response_model=list[NotificationResponse],
)
async def get_my_notifications(
    service: Annotated[NotificationService, Depends(get_notification_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    return await service.get_user_notifications(user_id=current_user.id)


@notification_router.patch(
    "/me/notification/{notification_id}/read",
    status_code=HTTPStatus.OK,
    response_model=NotificationResponse,
)
async def mark_as_read(
    notification_id: int,
    service: Annotated[NotificationService, Depends(get_notification_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    return await service.mark_as_read(id=notification_id, user_id=current_user.id)
