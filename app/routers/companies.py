import logging
from typing import Annotated
from http import HTTPStatus
from fastapi import APIRouter, Depends, Response

from app.schemas.company import CompanyDetail, CompanyCreate, CompanyUpdate
from app.schemas.user import UsersDetail
from app.services.company import CompanyService
from app.api.dependencies import get_company_service, get_current_user

logger = logging.getLogger(__name__)

companies_router = APIRouter(prefix="/companies", tags=["companies"])


@companies_router.post("", status_code=HTTPStatus.CREATED, response_model=CompanyDetail)
async def create(
    company: CompanyCreate,
    service: Annotated[CompanyService, Depends(get_company_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    return await service.create_company(company=company, owner_id=current_user.id)


@companies_router.get(
    "/{company_id}", status_code=HTTPStatus.OK, response_model=CompanyDetail
)
async def get(
    company_id: int, service: Annotated[CompanyService, Depends(get_company_service)]
):
    return await service.get_company_by_id(company_id)


@companies_router.get(
    "/", status_code=HTTPStatus.OK, response_model=list[CompanyDetail]
)
async def get_all(
    service: Annotated[CompanyService, Depends(get_company_service)],
    skip: int = 0,
    limit: int = 10,
):
    return await service.get_companies(skip=skip, limit=limit)


@companies_router.patch(
    "/{company_id}", status_code=HTTPStatus.OK, response_model=CompanyDetail
)
async def update(
    company_id: int,
    company_in: CompanyUpdate,
    service: Annotated[CompanyService, Depends(get_company_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    return await service.update_company(company_id, company_in, current_user.id)


@companies_router.delete("/{company_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete(
    company_id: int,
    service: Annotated[CompanyService, Depends(get_company_service)],
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
):
    await service.delete_company(company_id, current_user.id)
    return
