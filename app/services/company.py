import logging

from app.schemas.company import CompanyCreate, CompanyUpdate
from app.models.company import Company
from app.models.membership import CompanyMember, MembershipStatus, Role
from app.repository.company import CompanyRepository
from app.repository.membership import MembershipRepository
from app.core.exceptions import (
    CompanyNotFoundError,
    PermissionDeniedError,
    CompanyAlreadyExistsError,
    DBError,
)

logger = logging.getLogger(__name__)


class CompanyService:
    def __init__(self, repo: CompanyRepository, membership_repo: MembershipRepository):
        self.repo = repo
        self.membership_repo = membership_repo

    async def create_company(self, company: CompanyCreate, owner_id: int) -> Company:
        new_company = Company(**company.model_dump(), owner_id=owner_id)
        try:
            created_company = await self.repo.create(new_company)
            owner_membership = CompanyMember(
                user_id=owner_id,
                company_id=created_company.id,
                status=MembershipStatus.ACCEPTED,
                role=Role.OWNER,
            )
            await self.membership_repo.create(owner_membership)
            await self.repo.commit()
            logger.info(f"New company created: {created_company.name}")
            return created_company
        except (DBError, CompanyAlreadyExistsError) as e:
            logger.error(
                f"Failed to create company '{new_company.name}': {e}", exc_info=True
            )
            await self.repo.rollback()
            raise

    async def get_company_by_id(self, id: int) -> Company:
        company = await self.repo.get_by_id(id)
        if not company:
            raise CompanyNotFoundError(identifier=id)
        return company

    async def get_by_owner_id(
        self, owner_id: int, skip: int = 0, limit: int = 10
    ) -> list[Company]:
        companies = await self.repo.get_by_owner_id(owner_id, skip=skip, limit=limit)

        return companies

    async def get_companies(self, skip: int = 0, limit: int = 10) -> list[Company]:
        return await self.repo.get_all(skip=skip, limit=limit)

    async def update_company(
        self,
        id: int,
        company_in: CompanyUpdate,
        user_id: int,
    ) -> Company:
        company = await self.get_company_by_id(id)

        if user_id != company.owner_id:
            raise PermissionDeniedError()

        company_fields = company_in.model_dump(exclude_unset=True)

        for key, value in company_fields.items():
            setattr(company, key, value)

        try:
            updated_company = await self.repo.update(company)
            await self.repo.commit()
            logger.info(f"Company updated: {updated_company.name}")
            return updated_company
        except DBError as e:
            logger.error(f"Failed to update company id={id}: {e}", exc_info=True)
            await self.repo.rollback()
            raise

    async def delete_company(
        self,
        id: int,
        user_id: int,
    ) -> bool:
        company = await self.get_company_by_id(id)

        if user_id != company.owner_id:
            raise PermissionDeniedError()
        try:
            await self.repo.delete(company)
            await self.repo.commit()
            logger.info(f"Company deleted: {company.name}")
            return True
        except DBError as e:
            logger.error(f"Failed to delete company id={id}: {e}", exc_info=True)
            await self.repo.rollback()
            raise
