import logging
from datetime import datetime, timezone, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import DBError
from app.db.database import async_session_maker
from app.models.membership import MembershipStatus
from app.models.notification import Notification
from app.repository.membership import MembershipRepository
from app.repository.notification import NotificationRepository
from app.repository.quiz import QuizRepository
from app.repository.quiz_attempt import QuizAttemptRepository

logger = logging.getLogger(__name__)


scheduler = AsyncIOScheduler()


async def check_quiz_completion_job(session: AsyncSession) -> None:
    quiz_repo = QuizRepository(session)
    member_repo = MembershipRepository(session)
    attempt_repo = QuizAttemptRepository(session)
    notification_repo = NotificationRepository(session)

    quizzes = await quiz_repo.get_all()

    for quiz in quizzes:
        members = await member_repo.get_all_by_company_and_status(
            company_id=quiz.company_id, status=MembershipStatus.ACCEPTED
        )

        for member in members:
            last = await attempt_repo.get_last_by_user_and_quiz(
                user_id=member.user_id, quiz_id=quiz.id
            )

            overdue = last is None or datetime.now(
                timezone.utc
            ) - last.took_at > timedelta(hours=quiz.frequency)
            if overdue:
                await notification_repo.create(
                    Notification(
                        user_id=member.user_id,
                        message=f"Don't forget to complete quiz '{quiz.title}'!",
                    )
                )

    try:
        await session.commit()
    except SQLAlchemyError as e:
        logger.error(f"Error with DB: {e}")
        await session.rollback()
        raise DBError


@scheduler.scheduled_job("cron", hour=0, minute=0)
async def check_quiz_completion():
    async with async_session_maker() as session:
        await check_quiz_completion_job(session)
