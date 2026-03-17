import functools
import logging
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


class AppBaseError(Exception):
    message = "An unexpected error occurred"

    def __init__(self, message: str = None):
        self.message = message or self.message
        super().__init__(self.message)


class ObjectNotFoundError(AppBaseError):
    def __init__(self, identifier: str | int, entity_name: str = "Object"):
        self.identifier = identifier
        self.entity_name = entity_name
        self.message = f"{entity_name} {identifier} not found"
        super().__init__(self.message)


class UserNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int):
        super().__init__(identifier, entity_name="User")


class ConflictError(AppBaseError):
    def __init__(self, identifier: str | int, entity_name: str = "Object"):
        self.identifier = identifier
        self.entity_name = entity_name
        self.message = f"{entity_name} with {identifier} already exists"
        super().__init__(self.message)


class UserAlreadyExistsError(ConflictError):
    def __init__(self, identifier: str = ""):
        self.identifier = identifier
        super().__init__(identifier, entity_name="User")


class DBError(AppBaseError):
    message = "Internal Database Error"

    def __init__(self, message: str = None):
        super().__init__(message)


def handle_db_error(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except SQLAlchemyError as e:
            logger.error(f"Database error in {func.__name__}: {e}")
            raise DBError()

    return wrapper


class AuthError(AppBaseError):
    message = "Authentication failed"

    def __init__(self, message: str = None):
        super().__init__(message)


class WrongPasswordError(AuthError):
    message = "Wrong password, please try again"

    def __init__(self):
        super().__init__()


class CredentialsError(AuthError):
    message = "Credentials not valid"

    def __init__(self):
        super().__init__()


class PermissionDeniedError(Exception):
    def __init__(self):
        super().__init__("Permission denied")
