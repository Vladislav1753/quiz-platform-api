from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql.expression import select
from sqlalchemy.orm import selectinload

from app.models.quiz import Quiz
from app.models.question import Question
from app.repository.utils import handle_db_error
from app.core.exceptions import DBError


class QuizRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    @handle_db_error
    async def create(self, quiz: Quiz) -> Quiz:
        self.session.add(quiz)
        await self.session.flush()
        await self.session.refresh(quiz)
        return quiz

    @handle_db_error
    async def get_by_id(self, id: int) -> Quiz | None:
        query = (
            select(Quiz)
            .options(selectinload(Quiz.questions).selectinload(Question.answers))
            .where(Quiz.id == id)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    @handle_db_error
    async def get_by_company_id(
        self, company_id: int, skip: int = 0, limit: int = 10
    ) -> list[Quiz]:
        query = (
            select(Quiz).where(Quiz.company_id == company_id).offset(skip).limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_by_title_company_id(self, title: str, company_id: int) -> Quiz:
        query = select(Quiz).where(Quiz.title == title, Quiz.company_id == company_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    @handle_db_error
    async def get_all(self) -> list[Quiz]:
        query = select(Quiz)
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def update(self, quiz: Quiz) -> Quiz | None:
        await self.session.flush()
        await self.session.refresh(quiz)
        return quiz

    @handle_db_error
    async def delete(self, quiz: Quiz):
        await self.session.delete(quiz)
        await self.session.flush()
