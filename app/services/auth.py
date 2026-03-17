import logging
import jwt
from jwt import PyJWKClient
from app.services.user import UserService
from app.core.exceptions import UserNotFoundError, WrongPasswordError, CredentialsError
from app.core.security import verify_password, create_access_token
from app.core.config import settings

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, user_service: UserService):
        self.user_service = user_service
        self.jwks_client = PyJWKClient(settings.jwks_url)

    async def authenticate_user(self, email: str, password: str) -> str:
        try:
            user = await self.user_service.get_user_by_email(email)

            if not verify_password(
                plain_password=password, hashed_password=user.hashed_password
            ):
                raise WrongPasswordError()
        except (UserNotFoundError, WrongPasswordError):
            raise CredentialsError()
        token_data = {"sub": str(user.id), "email": user.email}
        access_token = create_access_token(data=token_data)
        return access_token

    async def verify_token(self, token: str) -> dict:
        try:
            unverified_header = jwt.get_unverified_header(token)
            is_social = bool(
                unverified_header.get("kid") and unverified_header.get("alg") == "RS256"
            )

            if is_social:
                signing_key = self.jwks_client.get_signing_key_from_jwt(token)
                payload = jwt.decode(
                    token,
                    signing_key.key,
                    algorithms=settings.auth0_algorithms,
                    audience=settings.auth0_audience,
                )
                email = payload.get(settings.email_claim)
            else:
                payload = jwt.decode(
                    token, key=settings.secret_key, algorithms=[settings.algorithm]
                )
                email = payload.get("email")

            if not email:
                raise CredentialsError()

            return {"email": email, "is_social": is_social}

        except (jwt.PyJWTError, ValueError):
            raise CredentialsError()
