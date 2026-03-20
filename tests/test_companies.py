import pytest
import uuid
from http import HTTPStatus
from httpx import AsyncClient

from app.schemas.user import UsersDetail
from app.schemas.company import CompanyDetail
from tests.utils import generate_signup_data, generate_company_data


@pytest.mark.anyio
async def test_create_company(client: AsyncClient, auth_overrider):
    user_data = generate_signup_data().model_dump()
    user_resp = await client.post("/users", json=user_data)
    current_user = UsersDetail(**user_resp.json())
    auth_overrider(current_user)

    company_data = generate_company_data().model_dump()
    response = await client.post("/companies", json=company_data)

    assert response.status_code == HTTPStatus.CREATED
    data = response.json()
    assert data["name"] == company_data["name"]
    assert data["owner_id"] == current_user.id


@pytest.mark.anyio
async def test_get_company_by_id(client: AsyncClient, auth_overrider):
    user_resp = await client.post("/users", json=generate_signup_data().model_dump())
    user = UsersDetail(**user_resp.json())
    auth_overrider(user)

    company_in = generate_company_data().model_dump()
    create_resp = await client.post("/companies", json=company_in)
    company_id = create_resp.json()["id"]

    response = await client.get(f"/companies/{company_id}")

    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert data["id"] == company_id
    assert data["name"] == company_in["name"]


@pytest.mark.anyio
async def test_update_company_ownership(client: AsyncClient, auth_overrider):
    owner_resp = await client.post("/users", json=generate_signup_data().model_dump())
    owner = UsersDetail(**owner_resp.json())

    auth_overrider(owner)
    comp_resp = await client.post(
        "/companies", json=generate_company_data().model_dump()
    )
    company = CompanyDetail(**comp_resp.json())

    other_user_resp = await client.post(
        "/users", json=generate_signup_data().model_dump()
    )
    other_user = UsersDetail(**other_user_resp.json())

    auth_overrider(other_user)
    new_name = f"Updated Corp {uuid.uuid4().hex[:6]}"
    patch_data = {"name": new_name}
    response = await client.patch(f"/companies/{company.id}", json=patch_data)

    assert response.status_code == HTTPStatus.FORBIDDEN

    auth_overrider(owner)
    response = await client.patch(f"/companies/{company.id}", json=patch_data)

    assert response.status_code == HTTPStatus.OK
    assert response.json()["name"] == new_name


@pytest.mark.anyio
async def test_delete_company(client: AsyncClient, auth_overrider):
    user_resp = await client.post("/users", json=generate_signup_data().model_dump())
    user = UsersDetail(**user_resp.json())
    auth_overrider(user)

    comp_resp = await client.post(
        "/companies", json=generate_company_data().model_dump()
    )
    company_id = comp_resp.json()["id"]

    response = await client.delete(f"/companies/{company_id}")
    assert response.status_code == HTTPStatus.NO_CONTENT

    get_resp = await client.get(f"/companies/{company_id}")
    assert get_resp.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.anyio
async def test_list_companies(client: AsyncClient, auth_overrider):
    user_resp = await client.post("/users", json=generate_signup_data().model_dump())
    auth_overrider(UsersDetail(**user_resp.json()))

    await client.post("/companies", json=generate_company_data().model_dump())
    await client.post("/companies", json=generate_company_data().model_dump())

    response = await client.get("/companies/")

    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2
