import pytest
from http import HTTPStatus
from httpx import AsyncClient
from app.schemas.user import UsersDetail
from tests.utils import generate_signup_data


@pytest.mark.anyio
async def test_create_user(client: AsyncClient):
    user_data = generate_signup_data().model_dump()
    response = await client.post("/users", json=user_data)

    assert response.status_code == HTTPStatus.CREATED
    data = response.json()
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]
    assert "id" in data


@pytest.mark.anyio
async def test_get_user_by_id(client: AsyncClient):
    user_data = generate_signup_data().model_dump()
    create_response = await client.post("/users", json=user_data)
    user_id = create_response.json()["id"]

    response = await client.get(f"/users/{user_id}")
    assert response.status_code == HTTPStatus.OK
    assert response.json()["email"] == user_data["email"]


@pytest.mark.anyio
async def test_get_update_user(client: AsyncClient, auth_overrider):
    user_data = generate_signup_data().model_dump()
    create_response = await client.post("/users", json=user_data)
    created_user_json = create_response.json()

    current_user = UsersDetail(**created_user_json)
    auth_overrider(current_user)

    json_data = {"username": "new_name"}
    response = await client.patch(f"/users/{current_user.id}", json=json_data)

    assert response.status_code == HTTPStatus.OK
    assert response.json()["username"] == json_data["username"]


@pytest.mark.anyio
async def test_list_users(client: AsyncClient):
    await client.post("/users", json=generate_signup_data().model_dump())
    await client.post("/users", json=generate_signup_data().model_dump())

    response = await client.get("/users/")

    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2


@pytest.mark.anyio
async def test_delete_user(client: AsyncClient, auth_overrider):
    user_data = generate_signup_data().model_dump()
    create_response = await client.post("/users", json=user_data)
    created_user_json = create_response.json()

    current_user = UsersDetail(**created_user_json)
    auth_overrider(current_user)

    response = await client.delete(f"/users/{created_user_json['id']}")
    assert response.status_code == HTTPStatus.NO_CONTENT

    other_user_id = created_user_json["id"] + 1
    response = await client.delete(f"/users/{other_user_id}")
    assert response.status_code == HTTPStatus.FORBIDDEN

    get_response = await client.get(f"/users/{created_user_json['id']}")
    assert get_response.status_code == HTTPStatus.NOT_FOUND
