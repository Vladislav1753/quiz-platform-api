import pytest
from unittest.mock import MagicMock, patch
import uuid
from app.schemas.user import SignUp, UserUpdate

from app.services.auth import AuthService
from app.services.user import UserService
from app.core.exceptions import UserNotFoundError


def generate_signup_data() -> SignUp:
    unique_suffix = str(uuid.uuid4())[:8]
    return SignUp(
        username=f"srv_user_{unique_suffix}",
        email=f"srv_{unique_suffix}@example.com",
        password="servicepassword",
    )


@pytest.mark.anyio
async def test_authenticate(auth_service: AuthService, user_service: UserService):
    user_in = generate_signup_data()

    user = await user_service.create_user(user_in)

    token = await auth_service.authenticate_user(
        email=user.email, password=user_in.password
    )

    assert token is not None


@pytest.mark.anyio
async def test_verify_token_auth0_logic(
    auth_service: AuthService, user_service: UserService
):
    fake_token = "some.fake.token"

    with patch("jwt.get_unverified_header") as mock_header, patch(
        "jwt.decode"
    ) as mock_decode, patch.object(
        auth_service.jwks_client, "get_signing_key_from_jwt"
    ) as mock_key:
        mock_header.return_value = {"kid": "test_kid", "alg": "RS256"}
        mock_key.return_value = MagicMock(key="fake_pub_key")
        mock_decode.return_value = {
            "https://my-fastapi-api.com/email": "test@social.com"
        }

        result = await auth_service.verify_token(fake_token)

        assert result["email"] == "test@social.com"
        assert result["is_social"] is True


@pytest.mark.anyio
async def test_verify_token(auth_service: AuthService, user_service: UserService):
    fake_token = "some.fake.token"

    with patch("jwt.get_unverified_header") as mock_header, patch(
        "jwt.decode"
    ) as mock_decode:
        mock_header.return_value = {"alg": "HS256"}
        mock_decode.return_value = {"email": "test@social.com"}

        result = await auth_service.verify_token(fake_token)

        assert result["email"] == "test@social.com"
        assert result["is_social"] is False
