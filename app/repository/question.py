from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql.expression import select
from sqlalchemy.orm import selectinload

from app.models.question import Question
from app.models.answer import Answer
from app.repository.utils import handle_db_error
from app.core.exceptions import DBError


class QuestionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    @handle_db_error
    async def get_by_id(self, id: int) -> Question | None:
        query = (
            select(Question)
            .options(selectinload(Question.answers))
            .where(Question.id == id)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    @handle_db_error
    async def get_by_title_and_quiz_id(
        self, title: str, quiz_id: int
    ) -> Question | None:
        query = (
            select(Question)
            .options(selectinload(Question.answers))
            .where(Question.title == title, Question.quiz_id == quiz_id)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    @handle_db_error
    async def create(self, question: Question) -> Question:
        self.session.add(question)
        await self.session.flush()
        await self.session.refresh(question)
        return question

    @handle_db_error
    async def update(self, question: Question) -> Question:
        await self.session.flush()
        await self.session.refresh(question)
        return question

    @handle_db_error
    async def delete(self, question: Question):
        await self.session.delete(question)
        await self.session.flush()
