import logging
from app.repository.notification import NotificationRepository
from app.core.exceptions import (
    DBError,
    PermissionDeniedError,
    NotificationNotFoundError,
)
from app.schemas.notification import NotificationResponse
from app.models.notification import Notification as NotificationModel

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, repo: NotificationRepository):
        self.repo = repo

    async def get_user_notifications(self, user_id: int) -> list[NotificationResponse]:
        notifications = await self.repo.get_by_user_id(user_id)
        return [NotificationResponse.model_validate(n) for n in notifications]

    async def mark_as_read(self, id: int, user_id: int) -> NotificationResponse:

        notification = await self.repo.get_by_id(id=id)
        if not notification:
            raise NotificationNotFoundError(identifier=id)
        if user_id != notification.user_id:
            raise PermissionDeniedError()

        try:
            notification.is_read = True
            result = await self.repo.update(notification)
            await self.repo.commit()
            logger.info(
                f"Notification id={id} marked as 'read'",
            )
            return NotificationResponse.model_validate(result)
        except DBError as e:
            logger.error(
                f"Failed to mark notification id={id}: {e}",
                exc_info=True,
            )
            await self.repo.rollback()
            raise

    async def create_for_members(self, user_ids: list[int], quiz_title: str) -> None:
        for user_id in user_ids:
            await self.repo.create(
                NotificationModel(
                    user_id=user_id,
                    message=f"New quiz '{quiz_title}' is available in your company!",
                )
            )
