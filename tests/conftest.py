import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.config import dbconfig
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.db.database import get_db
from app.models.user import Base
from app.services.user import UserService
from app.services.company import CompanyService
from app.services.auth import AuthService
from app.repository.user import UserRepository
from app.repository.company import CompanyRepository
from app.api.dependencies import get_current_user
from tests.utils import generate_signup_data

test_engine = create_async_engine(dbconfig.db_url, echo=True)
TestSessionLocal = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture
def auth_overrider():
    def _override(user_obj):
        app.dependency_overrides[get_current_user] = lambda: user_obj
        return user_obj

    yield _override

    app.dependency_overrides.clear()


async def get_test_db():
    async with TestSessionLocal() as session:
        yield session


@pytest.fixture
def user_service(db_session):
    repo = UserRepository(session=db_session)
    return UserService(repo=repo)


@pytest.fixture
def company_service(db_session):
    repo = CompanyRepository(session=db_session)
    return CompanyService(repo=repo)


@pytest.fixture
def auth_service(db_session):
    repo = UserRepository(session=db_session)
    user_service = UserService(repo=repo)
    return AuthService(user_service=user_service)


@pytest.fixture(autouse=True)
def setup_db_override():
    app.dependency_overrides[get_db] = get_test_db
    yield
    app.dependency_overrides.clear()


@pytest.fixture(scope="session", autouse=True)
async def setup_test_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client


@pytest.fixture
async def db_session():
    async with TestSessionLocal() as session:
        yield session


@pytest.fixture
def create_user(user_service):
    async def _create():
        user_in = generate_signup_data()
        return await user_service.create_user(user_in)

    return _create
