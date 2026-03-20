from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.sql.expression import select

from app.models.user import User
from app.core.exceptions import UserAlreadyExistsError, DBError
from app.repository.utils import handle_db_error


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    async def create(self, user: User) -> User:
        try:
            self.session.add(user)
            await self.session.flush()
            await self.session.refresh(user)
            return user
        except IntegrityError:
            raise UserAlreadyExistsError(identifier=user.email)
        except SQLAlchemyError:
            raise DBError()

    @handle_db_error
    async def get_by_id(self, user_id: int) -> User | None:
        return await self.session.get(User, user_id)

    @handle_db_error
    async def get_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    @handle_db_error
    async def get_all(self, skip: int = 0, limit: int = 10) -> list[User]:
        query = select(User).offset(skip).limit(limit)
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def update(self, user: User) -> User | None:
        await self.session.flush()
        await self.session.refresh(user)
        return user

    @handle_db_error
    async def delete(self, user: User):
        await self.session.delete(user)
        await self.session.flush()
