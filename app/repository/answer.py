from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql.expression import select

from app.models.answer import Answer
from app.repository.utils import handle_db_error
from app.core.exceptions import DBError


class AnswerRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    @handle_db_error
    async def get_by_id(self, id: int) -> Answer | None:
        query = select(Answer).where(Answer.id == id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def create(self, answer: Answer) -> Answer:
        try:
            self.session.add(answer)
            await self.session.flush()
            await self.session.refresh(answer)
            return answer
        except SQLAlchemyError:
            raise DBError()

    @handle_db_error
    async def update(self, answer: Answer) -> Answer:
        await self.session.flush()
        await self.session.refresh(answer)
        return answer

    @handle_db_error
    async def delete(self, answer: Answer):
        await self.session.delete(answer)
        await self.session.flush()
