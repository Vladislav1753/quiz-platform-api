import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.core.exceptions import RedisCacheNotFoundError
from app.main import app
from app.core.config import dbconfig
from app.db.database import get_db
from app.models.user import Base
from app.repository.notification import NotificationRepository
from app.repository.quiz import QuizRepository
from app.repository.question import QuestionRepository
from app.repository.answer import AnswerRepository
from app.repository.quiz_attempt import QuizAttemptRepository
from app.services.export import ExportService
from app.services.notification import NotificationService
from app.services.quiz import QuizService
from app.services.user import UserService
from app.services.company import CompanyService
from app.services.auth import AuthService
from app.services.membership import MembershipService
from app.repository.user import UserRepository
from app.repository.company import CompanyRepository
from app.repository.membership import MembershipRepository
from app.api.dependencies import get_current_user
from tests.utils import generate_signup_data, generate_company_data, generate_quiz_data

test_engine = create_async_engine(dbconfig.db_url, echo=True)
TestSessionLocal = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture
def mock_redis_service():
    service = AsyncMock()
    service.store_quiz_attempt = AsyncMock(return_value=True)
    service.get_quiz_attempt = AsyncMock(
        side_effect=RedisCacheNotFoundError(key="quiz_attempt:1")
    )
    return service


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
    membership_repo = MembershipRepository(session=db_session)
    return CompanyService(repo=repo, membership_repo=membership_repo)


@pytest.fixture
def auth_service(db_session):
    repo = UserRepository(session=db_session)
    user_service = UserService(repo=repo)
    return AuthService(user_service=user_service)


@pytest.fixture
def notification_service(db_session):
    repo = NotificationRepository(session=db_session)
    return NotificationService(repo=repo)


@pytest.fixture
def quiz_service(db_session, mock_redis_service, notification_service):
    repo = QuizRepository(session=db_session)
    membership_repo = MembershipRepository(session=db_session)
    question_repo = QuestionRepository(session=db_session)
    answer_repo = AnswerRepository(session=db_session)
    quiz_attempt_repo = QuizAttemptRepository(session=db_session)
    redis_service = mock_redis_service
    notification_service = notification_service
    return QuizService(
        repo=repo,
        membership_repo=membership_repo,
        question_repo=question_repo,
        answer_repo=answer_repo,
        quiz_attempt_repo=quiz_attempt_repo,
        notification_service=notification_service,
        redis_service=redis_service,
    )


@pytest.fixture
def export_service(db_session, mock_redis_service):
    return ExportService(
        repo=QuizRepository(session=db_session),
        membership_repo=MembershipRepository(session=db_session),
        redis_service=mock_redis_service,
    )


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
def membership_service(db_session):
    membership_repo = MembershipRepository(session=db_session)
    company_repo = CompanyRepository(session=db_session)
    return MembershipService(membership_repo=membership_repo, company_repo=company_repo)


@pytest.fixture
def create_user(user_service):
    async def _create():
        user_in = generate_signup_data()
        return await user_service.create_user(user_in)

    return _create


@pytest.fixture
def create_company(company_service, create_user):
    async def _create(owner_id=None):
        if owner_id is None:
            user = await create_user()
            owner_id = user.id
        return await company_service.create_company(
            generate_company_data(), owner_id=owner_id
        )

    return _create


@pytest.fixture
def create_quiz(quiz_service, create_company, create_user):
    async def _create(user_id=None, company_id=None, quiz_data=None):
        if user_id is None:
            user = await create_user()
            user_id = user.id

        if company_id is None:
            company = await create_company(owner_id=user_id)
            company_id = company.id

        if quiz_data is None:
            quiz_data = generate_quiz_data()

        return await quiz_service.create_quiz(
            user_id=user_id, company_id=company_id, quiz=quiz_data
        )

    return _create
