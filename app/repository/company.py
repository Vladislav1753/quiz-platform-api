from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.sql.expression import select

from app.models.company import Company
from app.repository.utils import handle_db_error
from app.core.exceptions import CompanyAlreadyExistsError, DBError


class CompanyRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    async def create(self, company: Company) -> Company:
        try:
            self.session.add(company)
            await self.session.flush()
            await self.session.refresh(company)
            return company
        except IntegrityError:
            raise CompanyAlreadyExistsError(identifier=company.name)
        except SQLAlchemyError:
            raise DBError()

    @handle_db_error
    async def get_by_id(self, id: int) -> Company | None:
        return await self.session.get(Company, id)

    @handle_db_error
    async def get_by_owner_id(self, owner_id: int, limit: int = 10) -> list[Company]:
        query = select(Company).where(Company.owner_id == owner_id).limit(limit)
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def get_all(self, skip: int = 0, limit: int = 10) -> list[Company]:
        query = select(Company).offset(skip).limit(limit)
        result = await self.session.execute(query)
        return result.scalars().all()

    @handle_db_error
    async def update(self, company: Company) -> Company | None:
        await self.session.flush()
        await self.session.refresh(company)
        return company

    @handle_db_error
    async def delete(self, company: Company):
        await self.session.delete(company)
        await self.session.flush()
