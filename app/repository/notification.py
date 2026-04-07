from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.expression import select
from app.models.notification import Notification
from app.repository.utils import handle_db_error


class NotificationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    @handle_db_error
    async def create(self, notification: Notification) -> Notification:
        self.session.add(notification)
        await self.session.flush()
        await self.session.refresh(notification)
        return notification

    @handle_db_error
    async def get_by_user_id(
        self,
        user_id,
    ) -> List[Notification]:
        query = select(Notification).where(
            Notification.user_id == user_id,
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_by_id(self, id: int) -> Notification | None:
        query = select(Notification).where(Notification.id == id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    @handle_db_error
    async def update(self, notification: Notification) -> Notification:
        await self.session.flush()
        await self.session.refresh(notification)
        return notification

    @handle_db_error
    async def delete(self, notification: Notification) -> None:
        await self.session.delete(notification)
        await self.session.flush()
