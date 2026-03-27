from typing import Annotated
from jwt import PyJWKClient
from fastapi import Depends
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
)
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.db.database import get_db
from app.models.user import User
from app.repository.user import UserRepository
from app.repository.company import CompanyRepository
from app.repository.membership import MembershipRepository
from app.services.user import UserService
from app.services.auth import AuthService
from app.services.company import CompanyService
from app.services.membership import MembershipService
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
