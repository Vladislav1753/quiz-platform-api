import pytest
import uuid
from app.schemas.company import CompanyUpdate
from app.services.company import CompanyService
from app.core.exceptions import CompanyNotFoundError, PermissionDeniedError
from tests.utils import generate_company_data


@pytest.mark.anyio
async def test_service_create_company(company_service: CompanyService, create_user):
    user = await create_user()
    user_id = user.id

    company_in = generate_company_data()

    company = await company_service.create_company(company=company_in, owner_id=user_id)

    assert company.id is not None
    assert company.name == company_in.name
    assert company.owner_id == user_id
    assert company.is_visible is True


@pytest.mark.anyio
async def test_service_get_company_by_id(company_service: CompanyService, create_user):
    user = await create_user()
    user_id = user.id

    company_in = generate_company_data()
    created_company = await company_service.create_company(
        company=company_in, owner_id=user_id
    )

    found_company = await company_service.get_company_by_id(created_company.id)

    assert found_company is not None
    assert found_company.id == created_company.id
    assert found_company.name == created_company.name


@pytest.mark.anyio
async def test_service_get_companies(company_service: CompanyService, create_user):
    user = await create_user()
    user_id = user.id

    other_user = await create_user()
    other_user_id = other_user.id

    await company_service.create_company(generate_company_data(), owner_id=user_id)
    await company_service.create_company(
        generate_company_data(), owner_id=other_user_id
    )

    companies = await company_service.get_companies(skip=0, limit=10)

    assert isinstance(companies, list)
    assert len(companies) >= 2


@pytest.mark.anyio
async def test_service_update_company(company_service: CompanyService, create_user):
    user = await create_user()
    user_id = user.id

    other_user = await create_user()
    other_user_id = other_user.id

    company_in = generate_company_data()
    created_company = await company_service.create_company(company_in, owner_id=user_id)

    new_name = f"Updated Corp {uuid.uuid4().hex[:6]}"
    update_data = CompanyUpdate(name=new_name)

    with pytest.raises(PermissionDeniedError):
        await company_service.update_company(
            id=created_company.id, company_in=update_data, user_id=other_user_id
        )

    updated_company = await company_service.update_company(
        id=created_company.id, company_in=update_data, user_id=user_id
    )

    assert updated_company.name == new_name
    assert updated_company.owner_id == user_id


@pytest.mark.anyio
async def test_service_delete_company(company_service: CompanyService, create_user):
    user = await create_user()
    user_id = user.id

    other_user = await create_user()
    other_user_id = other_user.id

    created_company = await company_service.create_company(
        generate_company_data(), user_id
    )

    with pytest.raises(PermissionDeniedError):
        await company_service.delete_company(
            id=created_company.id, user_id=other_user_id
        )

    result = await company_service.delete_company(
        id=created_company.id, user_id=user_id
    )
    assert result is True

    with pytest.raises(CompanyNotFoundError):
        await company_service.get_company_by_id(created_company.id)
