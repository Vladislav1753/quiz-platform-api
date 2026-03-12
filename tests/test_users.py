import pytest
import uuid
from http import HTTPStatus
from httpx import AsyncClient


def generate_test_user():
    unique_suffix = str(uuid.uuid4())[:8]
    return {
        "username": f"test_name_{unique_suffix}",
        "email": f"test_{unique_suffix}@example.com",
        "password": "testpassword",
    }


@pytest.mark.anyio
async def test_create_user(client: AsyncClient):
    user_data = {
        "username": "test_name",
        "email": "test@example.com",
        "password": "testpassword",
    }
    response = await client.post("/users", json=user_data)

    assert response.status_code == HTTPStatus.CREATED
    data = response.json()
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]
    assert "id" in data


@pytest.mark.anyio
async def test_get_user_by_id(client: AsyncClient):
    user_data = generate_test_user()
    create_response = await client.post("/users", json=user_data)
    user_id = create_response.json()["id"]

    response = await client.get(f"/users/{user_id}")
    assert response.status_code == HTTPStatus.OK
    assert response.json()["email"] == user_data["email"]


@pytest.mark.anyio
async def test_get_update_user(client: AsyncClient):
    user_data = generate_test_user()
    create_response = await client.post("/users", json=user_data)
    user_id = create_response.json()["id"]

    new_data = {"username": "changed_username"}
    response = await client.patch(f"/users/{user_id}", json=new_data)

    assert response.status_code == HTTPStatus.OK
    assert response.json()["username"] == new_data["username"]


@pytest.mark.anyio
async def test_list_users(client: AsyncClient):
    await client.post("/users", json=generate_test_user())
    await client.post("/users", json=generate_test_user())

    response = await client.get("/users/")

    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2


@pytest.mark.anyio
async def test_delete_user(client: AsyncClient):
    user_data = generate_test_user()
    create_response = await client.post("/users", json=user_data)
    user_id = create_response.json()["id"]

    response = await client.delete(f"/users/{user_id}")
    assert response.status_code == HTTPStatus.NO_CONTENT

    get_response = await client.get(f"/users/{user_id}")
    assert get_response.status_code == HTTPStatus.NOT_FOUND
