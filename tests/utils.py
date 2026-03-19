import uuid
from app.schemas.user import SignUp
from app.schemas.company import CompanyCreate


def generate_company_data() -> CompanyCreate:
    unique_suffix = str(uuid.uuid4())[:8]
    return CompanyCreate(
        name=f"Test Corp {unique_suffix}",
        description=f"Description {unique_suffix}",
        is_visible=True,
    )


def generate_signup_data() -> SignUp:
    unique_suffix = str(uuid.uuid4())[:8]
    return SignUp(
        username=f"srv_user_{unique_suffix}",
        email=f"srv_{unique_suffix}@example.com",
        password="servicepassword",
    )
