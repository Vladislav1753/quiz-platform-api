import logging
import asyncio

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlalchemy.sql.expression import select

from app.db.database import get_db
from app.schemas.user import SignUp, UserUpdate
from app.core.security import get_password_hash
from app.models.user import User

logger = logging.getLogger(__name__)


async def create_user(db: AsyncSession, user: SignUp):
    hashed_password = get_password_hash(user.password)

    new_user = User(
        username=user.username, email=user.email, hashed_password=hashed_password
    )
    try:
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
    except IntegrityError:
        await db.rollback()
        raise ValueError("User with this email already exists")

    logger.info(f"New user created: {new_user.username}")
    return new_user


async def get_user_by_id(db: AsyncSession, user_id: int):
    return await db.get(User, user_id)


async def get_user_by_email(db: AsyncSession, email: str):
    query = select(User).where(User.email == email)

    result = await db.execute(query)

    return result.scalar_one_or_none()


async def get_users(db: AsyncSession, skip: int = 0, limit: int = 10):
    query = select(User).offset(skip).limit(limit)
    result = await db.execute(query)
    return result.scalars().all()


async def update_user(db: AsyncSession, user_id: int, user_in: UserUpdate):
    user = await get_user_by_id(db, user_id)
    if user is None:
        logger.error(f"User not found: {user_id}")
        return None

    user_fields = user_in.model_dump(exclude_unset=True)

    if user_in.password:
        hashed_password = get_password_hash(user_in.password)
        user_fields["hashed_password"] = hashed_password
        del user_fields["password"]

    for key, value in user_fields.items():
        setattr(user, key, value)

    await db.commit()
    await db.refresh(user)

    logger.info(f"User updated: {user.username}")
    return user


async def delete_user(db: AsyncSession, user_id: int):
    user = await get_user_by_id(db, user_id)
    if user is None:
        logger.error(f"User not found: {user_id}")
        return False

    await db.delete(user)
    await db.commit()
    logger.info(f"User deleted: {user.username}")
    return True
