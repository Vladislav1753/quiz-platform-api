import logging


from app.schemas.user import SignUp, UserUpdate
from app.core.security import get_password_hash
from app.core.exceptions import (
    UserAlreadyExistsError,
    UserNotFoundError,
    DBError,
    PermissionDeniedError,
)
from app.models.user import User
from app.repository.user import UserRepository

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def create_user(self, user: SignUp) -> User:
        hashed_password = get_password_hash(user.password)

        new_user = User(
            username=user.username,
            email=user.email,
            hashed_password=hashed_password,
        )
        try:
            created_user = await self.repo.create(new_user)
            await self.repo.commit()
            logger.info(f"New user created: {new_user.username}")
            return created_user
        except (UserAlreadyExistsError, DBError) as e:
            logger.error(
                f"Failed to create user '{new_user.username}': {e}", exc_info=True
            )
            await self.repo.rollback()
            raise

    async def create_social_user(self, mail: str) -> User:
        new_user = User(
            username=mail,
            email=mail,
            hashed_password=None,
        )
        try:
            created_user = await self.repo.create(new_user)
            await self.repo.commit()
            logger.info(f"New user from third party created: {new_user.username}")
            return created_user
        except (UserAlreadyExistsError, DBError) as e:
            logger.error(
                f"Failed to create social user '{new_user.email}': {e}", exc_info=True
            )
            await self.repo.rollback()
            raise

    async def get_user_by_id(self, user_id: int) -> User:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundError(identifier=user_id)
        return user

    async def get_user_by_email(self, email: str) -> User:
        user = await self.repo.get_by_email(email)
        if not user:
            raise UserNotFoundError(identifier=email)
        return user

    async def get_users(self, skip: int = 0, limit: int = 10) -> list[User]:
        return await self.repo.get_all(skip=skip, limit=limit)

    async def update_user(
        self, user_id: int, user_in: UserUpdate, current_user_id: int
    ) -> User:
        if user_id != current_user_id:
            raise PermissionDeniedError()
        user = await self.get_user_by_id(user_id)

        user_fields = user_in.model_dump(exclude_unset=True)
        if user_in.password:
            user_fields["hashed_password"] = get_password_hash(user_in.password)
            del user_fields["password"]

        for key, value in user_fields.items():
            setattr(user, key, value)

        try:
            updated_user = await self.repo.update(user)
            await self.repo.commit()
            logger.info(f"User updated: {updated_user.username}")
            return updated_user
        except DBError as e:
            logger.error(f"Failed to update user id={user_id}: {e}", exc_info=True)
            await self.repo.rollback()
            raise

    async def delete_user(self, user_id: int, current_user_id: int) -> bool:
        if user_id != current_user_id:
            raise PermissionDeniedError()

        user = await self.get_user_by_id(user_id)
        try:
            await self.repo.delete(user)
            await self.repo.commit()
            logger.info(f"User deleted: {user.username}")
            return True
        except DBError as e:
            logger.error(f"Failed to delete user id={user_id}: {e}", exc_info=True)
            await self.repo.rollback()
            raise
