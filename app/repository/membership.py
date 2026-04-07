from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.expression import select
from app.models.membership import CompanyMember, MembershipStatus
from app.repository.utils import handle_db_error


class MembershipRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    @handle_db_error
    async def create(self, membership: CompanyMember) -> CompanyMember:
        self.session.add(membership)
        await self.session.flush()
        await self.session.refresh(membership)
        return membership

    @handle_db_error
    async def get_by_user_and_status(
        self, user_id, status, skip: int = 0, limit: int = 10
    ) -> List[CompanyMember]:
        query = (
            select(CompanyMember)
            .where(
                CompanyMember.user_id == user_id,
                CompanyMember.status == status,
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_by_company_and_status(
        self, company_id, status, skip: int = 0, limit: int = 10
    ) -> List[CompanyMember]:
        query = (
            select(CompanyMember)
            .where(
                CompanyMember.company_id == company_id,
                CompanyMember.status == status,
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_all_by_company_and_status(
        self, company_id, status
    ) -> List[CompanyMember]:
        query = select(CompanyMember).where(
            CompanyMember.company_id == company_id,
            CompanyMember.status == status,
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_by_role(
        self, company_id, role, skip: int = 0, limit: int = 10
    ) -> List[CompanyMember]:
        query = (
            select(CompanyMember)
            .where(
                CompanyMember.company_id == company_id,
                CompanyMember.role == role,
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_by_ids(self, user_id: int, company_id: int) -> CompanyMember | None:
        query = select(CompanyMember).where(
            CompanyMember.user_id == user_id, CompanyMember.company_id == company_id
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    @handle_db_error
    async def update(self, membership: CompanyMember) -> CompanyMember:
        await self.session.flush()
        await self.session.refresh(membership)
        return membership

    @handle_db_error
    async def delete(self, membership: CompanyMember) -> None:
        await self.session.delete(membership)
        await self.session.flush()
