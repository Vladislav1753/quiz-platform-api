class AppBaseError(Exception):
    message = "An unexpected error occurred"

    def __init__(self, message: str = None):
        self.message = message or self.message
        super().__init__(self.message)


class BadRequest(AppBaseError):
    def __init__(self, message: str = None):
        self.message = message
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


class CompanyNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int):
        super().__init__(identifier, entity_name="Company")


class InvitationNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int):
        super().__init__(identifier, entity_name="Invitation")


class RequestNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int):
        super().__init__(identifier, entity_name="Membership request")


class MemberNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int):
        super().__init__(identifier, entity_name="Member")


class QuizNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int):
        super().__init__(identifier, entity_name="Quiz")


class QuestionNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int):
        super().__init__(identifier, entity_name="Question")


class AnswerNotFoundError(ObjectNotFoundError):
    def __init__(self, identifier: str | int):
        super().__init__(identifier, entity_name="Answer")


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


class CompanyAlreadyExistsError(ConflictError):
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(identifier, entity_name="Company")


class InvitationAlreadyExistsError(ConflictError):
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(identifier, entity_name="Invitation")


class RequestAlreadyExistsError(ConflictError):
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(identifier, entity_name="Request")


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
