import pytest
import uuid
from app.schemas.user import SignUp, UserUpdate
from app.services.user import (
    create_user,
    get_user_by_id,
    get_users,
    update_user,
    delete_user,
)


def generate_signup_data() -> SignUp:
    unique_suffix = str(uuid.uuid4())[:8]
    return SignUp(
        username=f"srv_user_{unique_suffix}",
        email=f"srv_{unique_suffix}@example.com",
        password="servicepassword",
    )


@pytest.mark.anyio
async def test_service_create_user(db_session):
    user_in = generate_signup_data()

    user = await create_user(db_session, user_in)

    assert user.id is not None
    assert user.username == user_in.username
    assert user.email == user_in.email
    assert user.hashed_password != user_in.password


@pytest.mark.anyio
async def test_service_get_user_by_id(db_session):
    user_in = generate_signup_data()
    created_user = await create_user(db_session, user_in)

    found_user = await get_user_by_id(db_session, created_user.id)

    assert found_user is not None
    assert found_user.id == created_user.id
    assert found_user.email == created_user.email


@pytest.mark.anyio
async def test_service_update_user(db_session):
    user_in = generate_signup_data()
    created_user = await create_user(db_session, user_in)

    update_data = UserUpdate(username="new_srv_username")
    updated_user = await update_user(db_session, created_user.id, update_data)

    assert updated_user is not None
    assert updated_user.username == "new_srv_username"
    assert updated_user.email == created_user.email


@pytest.mark.anyio
async def test_service_list_users(db_session):
    await create_user(db_session, generate_signup_data())
    await create_user(db_session, generate_signup_data())

    users = await get_users(db_session, skip=0, limit=10)

    assert isinstance(users, list)
    assert len(users) >= 2


@pytest.mark.anyio
async def test_service_delete_user(db_session):
    user_in = generate_signup_data()
    created_user = await create_user(db_session, user_in)

    is_deleted = await delete_user(db_session, created_user.id)

    assert is_deleted is True

    found_user = await get_user_by_id(db_session, created_user.id)
    assert found_user is None
