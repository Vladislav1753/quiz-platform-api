from enum import Enum


class EntityName(str, Enum):
    USER = "User"
    COMPANY = "Company"
    INVITATION = "Invitation"
    MEMBERSHIP_REQUEST = "Membership request"
    MEMBER = "Member"
    QUIZ = "Quiz"
    QUESTION = "Question"
    ANSWER = "Answer"
    QUIZ_ATTEMPT = "Quiz attempt"
    NOTIFICATION = "Notification"


class AppBaseError(Exception):
    message = "An unexpected error occurred"

    def __init__(self, message: str = None):
        self.message = message or self.message
        super().__init__(self.message)


class BadRequest(AppBaseError):
    def __init__(self, message: str = None):
        self.message = message
        super().__init__(self.message)


class RedisError(AppBaseError):
    def __init__(self, message: str = None):
        self.message = message
        super().__init__(self.message)


class RedisCacheNotFoundError(RedisError):
    def __init__(self, key: str):
        super().__init__(f"Cache key '{key}' not found")


class ObjectNotFoundError(AppBaseError):
    def __init__(
        self,
        identifier: str | int | None = None,
        entity_name: EntityName = EntityName.USER,
    ):
        self.identifier = identifier
        self.entity_name = entity_name
        self.message = (
            f"{entity_name} {identifier} not found"
            if identifier is not None
            else f"{entity_name} not found"
        )
        super().__init__(self.message)


class UserNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.USER)


class CompanyNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.COMPANY)


class InvitationNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.INVITATION)


class RequestNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.MEMBERSHIP_REQUEST)


class MemberNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.MEMBER)


class QuizNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.QUIZ)


class QuestionNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.QUESTION)


class AnswerNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.ANSWER)


class QuizAttemptNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.QUIZ_ATTEMPT)


class NotificationNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int | None = None):
        super().__init__(identifier, entity_name=EntityName.NOTIFICATION)


class ConflictError(AppBaseError):
    def __init__(
        self, identifier: str | int, entity_name: EntityName = EntityName.USER
    ):
        self.identifier = identifier
        self.entity_name = entity_name
        self.message = f"{entity_name} with {identifier} already exists"
        super().__init__(self.message)


class UserAlreadyExistsError(ConflictError):
    def __init__(self, identifier: str = ""):
        self.identifier = identifier
        super().__init__(identifier, entity_name=EntityName.USER)


class CompanyAlreadyExistsError(ConflictError):
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(identifier, entity_name=EntityName.COMPANY)


class InvitationAlreadyExistsError(ConflictError):
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(identifier, entity_name=EntityName.INVITATION)


class RequestAlreadyExistsError(ConflictError):
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(identifier, entity_name=EntityName.MEMBERSHIP_REQUEST)


class DBError(AppBaseError):
    message = "Internal Database Error"

    def __init__(self, message: str = None):
        super().__init__(message)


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


class ForbiddenError(AppBaseError):
    message = "Access to this resource is forbidden"

    def __init__(self, message: str = None):
        super().__init__(message)


class PermissionDeniedError(ForbiddenError):
    def __init__(self):
        super().__init__("Permission denied")
