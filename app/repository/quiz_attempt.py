from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql.expression import select
from sqlalchemy.orm import selectinload

from app.models.question import Question
from app.models.quiz_attempt import QuizAttempt
from app.repository.utils import handle_db_error
from app.core.exceptions import DBError


class QuizAttemptRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    @handle_db_error
    async def create(self, quiz_attempt: QuizAttempt) -> QuizAttempt:
        self.session.add(quiz_attempt)
        await self.session.flush()
        await self.session.refresh(quiz_attempt)
        return quiz_attempt

    @handle_db_error
    async def get_by_id(self, id: int) -> QuizAttempt | None:
        query = (
            select(QuizAttempt)
            .options(selectinload(QuizAttempt.answers))
            .where(QuizAttempt.id == id)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    @handle_db_error
    async def get_by_user_id(self, user_id: int) -> list[QuizAttempt]:
        query = (
            select(QuizAttempt)
            .options(selectinload(QuizAttempt.answers))
            .where(QuizAttempt.user_id == user_id)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_by_user_and_company_id(
        self, user_id: int, company_id: int
    ) -> list[QuizAttempt]:
        query = (
            select(QuizAttempt)
            .options(selectinload(QuizAttempt.answers))
            .where(QuizAttempt.user_id == user_id)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_all_by_user_and_company_id(
        self, user_id: int, company_id: int
    ) -> list[QuizAttempt]:
        query = select(QuizAttempt).where(
            QuizAttempt.user_id == user_id, QuizAttempt.company_id == company_id
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_last_by_user_and_quiz(
        self, user_id: int, quiz_id: int
    ) -> QuizAttempt | None:
        query = (
            select(QuizAttempt)
            .where(QuizAttempt.user_id == user_id, QuizAttempt.quiz_id == quiz_id)
            .order_by(QuizAttempt.took_at.desc())
            .limit(1)
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    @handle_db_error
    async def get_by_company_id(
        self, company_id: int, skip: int = 0, limit: int = 10
    ) -> list[QuizAttempt]:
        query = (
            select(QuizAttempt)
            .where(QuizAttempt.company_id == company_id)
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_all_by_company_id(self, company_id: int) -> list[QuizAttempt]:
        query = (
            select(QuizAttempt)
            .options(selectinload(QuizAttempt.answers))
            .where(QuizAttempt.company_id == company_id)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_all(self, skip: int = 0, limit: int = 10) -> list[QuizAttempt]:
        query = select(QuizAttempt).offset(skip).limit(limit)
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def delete(self, quiz: QuizAttempt):
        await self.session.delete(quiz)
        await self.session.flush()
