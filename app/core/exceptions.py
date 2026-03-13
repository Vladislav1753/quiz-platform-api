class UserNotFoundError(Exception):
    def __init__(self, identifier: str | int):
        self.identifier = identifier
        super().__init__(f"User {identifier} not found")


class UserAlreadyExistsError(Exception):
    def __init__(self, email: str = ""):
        self.email = email
        super().__init__("User with this email already exists")
