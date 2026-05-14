from typing import Annotated
from jwt import PyJWKClient
from fastapi import Depends
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.db.database import get_db
from app.db.redis import get_redis
from app.models.user import User
from app.repository.notification import NotificationRepository
from app.repository.quiz_attempt import QuizAttemptRepository
from app.repository.user import UserRepository
from app.repository.company import CompanyRepository
from app.repository.membership import MembershipRepository
from app.repository.quiz import QuizRepository
from app.repository.question import QuestionRepository
from app.repository.answer import AnswerRepository
from app.services.export import ExportService
from app.services.import_data import ImportService
from app.services.notification import NotificationService
from app.services.redis import RedisService
from app.services.user import UserService
from app.services.auth import AuthService
from app.services.company import CompanyService
from app.services.membership import MembershipService
from app.services.quiz import QuizService
from app.core.exceptions import UserNotFoundError

jwks_client = PyJWKClient(settings.jwks_url)


def get_repo(session: Annotated[AsyncSession, Depends(get_db)]) -> UserRepository:
    return UserRepository(session)


def get_service(repo: Annotated[UserRepository, Depends(get_repo)]) -> UserService:
    return UserService(repo)


def get_company_repo(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> CompanyRepository:
    return CompanyRepository(session)


def get_membership_repo(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> MembershipRepository:
    return MembershipRepository(session)


def get_quiz_repo(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> QuizRepository:
    return QuizRepository(session)


def get_quiz_attempt_repo(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> QuizAttemptRepository:
    return QuizAttemptRepository(session)


def get_question_repo(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> QuestionRepository:
    return QuestionRepository(session)


def get_answer_repo(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> AnswerRepository:
    return AnswerRepository(session)


def get_notification_repo(
    session: Annotated[AsyncSession, Depends(get_db)],
) -> NotificationRepository:
    return NotificationRepository(session)


def get_company_service(
    repo: Annotated[CompanyRepository, Depends(get_company_repo)],
    membership_repo: Annotated[MembershipRepository, Depends(get_membership_repo)],
) -> CompanyService:
    return CompanyService(repo, membership_repo)


def get_membership_service(
    membership_repo: Annotated[MembershipRepository, Depends(get_membership_repo)],
    company_repo: Annotated[CompanyRepository, Depends(get_company_repo)],
) -> MembershipService:
    return MembershipService(membership_repo, company_repo)


def get_auth_service(
    user_service: Annotated[UserService, Depends(get_service)],
) -> AuthService:
    return AuthService(user_service)


def get_redis_service(redis: Annotated[Redis, Depends(get_redis)]) -> RedisService:
    return RedisService(
        redis=redis,
    )


def get_notification_service(
    notification_repo: Annotated[
        NotificationRepository, Depends(get_notification_repo)
    ],
) -> NotificationService:
    return NotificationService(notification_repo)


def get_quiz_service(
    repo: Annotated[QuizRepository, Depends(get_quiz_repo)],
    membership_repo: Annotated[MembershipRepository, Depends(get_membership_repo)],
    question_repo: Annotated[QuestionRepository, Depends(get_question_repo)],
    answer_repo: Annotated[AnswerRepository, Depends(get_answer_repo)],
    quiz_attempt_repo: Annotated[QuizAttemptRepository, Depends(get_quiz_attempt_repo)],
    redis_service: Annotated[RedisService, Depends(get_redis_service)],
    notification_service: Annotated[
        NotificationService, Depends(get_notification_service)
    ],
) -> QuizService:
    return QuizService(
        repo,
        membership_repo,
        question_repo,
        answer_repo,
        quiz_attempt_repo,
        redis_service,
        notification_service,
    )


def get_import_service(
    repo: Annotated[QuizRepository, Depends(get_quiz_repo)],
    membership_repo: Annotated[MembershipRepository, Depends(get_membership_repo)],
    question_repo: Annotated[QuestionRepository, Depends(get_question_repo)],
) -> ImportService:
    return ImportService(
        repo,
        membership_repo,
        question_repo,
    )


def get_export_service(
    repo: Annotated[QuizRepository, Depends(get_quiz_repo)],
    membership_repo: Annotated[MembershipRepository, Depends(get_membership_repo)],
    redis_service: Annotated[RedisService, Depends(get_redis_service)],
) -> ExportService:
    return ExportService(
        repo,
        membership_repo,
        redis_service,
    )


security_scheme = HTTPBearer()


async def get_current_user(
    auth: Annotated[HTTPAuthorizationCredentials, Depends(security_scheme)],
    service: Annotated[UserService, Depends(get_service)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> User:
    token_data = await auth_service.verify_token(auth.credentials)

    email = token_data["email"]
    is_social = token_data["is_social"]

    try:
        return await service.get_user_by_email(email=email)
    except UserNotFoundError:
        if is_social:
            return await service.create_social_user(mail=email)
        raise
