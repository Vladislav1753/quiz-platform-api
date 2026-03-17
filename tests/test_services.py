import pytest
import uuid
from app.schemas.user import SignUp, UserUpdate

from app.services.user import UserService
from app.core.exceptions import UserNotFoundError, PermissionDeniedError


def generate_signup_data() -> SignUp:
    unique_suffix = str(uuid.uuid4())[:8]
    return SignUp(
        username=f"srv_user_{unique_suffix}",
        email=f"srv_{unique_suffix}@example.com",
        password="servicepassword",
    )


@pytest.mark.anyio
async def test_service_create_user(user_service: UserService):
    user_in = generate_signup_data()

    user = await user_service.create_user(user_in)

    assert user.id is not None
    assert user.username == user_in.username
    assert user.email == user_in.email
    assert user.hashed_password != user_in.password


@pytest.mark.anyio
async def test_service_create_social_user(user_service: UserService):
    user_in = generate_signup_data()

    user = await user_service.create_social_user(mail=user_in.email)

    assert user.id is not None
    assert user.email == user_in.email
    assert user.hashed_password is None
    assert user.username == user_in.email


@pytest.mark.anyio
async def test_service_get_user_by_id(user_service: UserService):
    user_in = generate_signup_data()
    created_user = await user_service.create_user(user_in)

    found_user = await user_service.get_user_by_id(created_user.id)

    assert found_user is not None
    assert found_user.id == created_user.id
    assert found_user.email == created_user.email


@pytest.mark.anyio
async def test_service_update_user(user_service: UserService):
    user_in = generate_signup_data()
    created_user = await user_service.create_user(user_in)

    current_user_id = created_user.id
    update_data = UserUpdate(username="new_srv_username")
    updated_user = await user_service.update_user(
        user_id=created_user.id, user_in=update_data, current_user_id=current_user_id
    )

    assert updated_user is not None
    assert updated_user.username == "new_srv_username"
    assert updated_user.email == created_user.email

    other_current_user_id = current_user_id + 1
    with pytest.raises(PermissionDeniedError):
        await user_service.update_user(
            user_id=created_user.id,
            user_in=update_data,
            current_user_id=other_current_user_id,
        )


@pytest.mark.anyio
async def test_service_list_users(user_service: UserService):
    await user_service.create_user(generate_signup_data())
    await user_service.create_user(generate_signup_data())

    users = await user_service.get_users(skip=0, limit=10)

    assert isinstance(users, list)
    assert len(users) >= 2


@pytest.mark.anyio
async def test_service_delete_user(user_service: UserService):
    user_in = generate_signup_data()
    created_user = await user_service.create_user(user_in)

    current_user_id = created_user.id

    other_current_user_id = current_user_id + 1
    with pytest.raises(PermissionDeniedError):
        await user_service.delete_user(
            user_id=created_user.id, current_user_id=other_current_user_id
        )

    is_deleted = await user_service.delete_user(
        user_id=created_user.id, current_user_id=current_user_id
    )
    assert is_deleted is True

    with pytest.raises(UserNotFoundError):
        await user_service.get_user_by_id(created_user.id)
