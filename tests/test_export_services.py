import pytest
from datetime import datetime, timezone

from app.core.exceptions import PermissionDeniedError
from app.models.membership import MembershipStatus
from app.schemas.membership import MembershipBase, MembershipUpdateStatus
from app.schemas.quiz_attempt import QuizAttemptResponse
from tests.utils import generate_quiz_data


@pytest.mark.anyio
async def test_export_my_attempts(export_service, mock_redis_service):
    fake_attempt = QuizAttemptResponse(
        id=1,
        quiz_id=1,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    mock_redis_service.get_attempts_by_user.return_value = [fake_attempt]

    response = await export_service.get_my_attempts(user_id=1, export_format="json")

    assert response.status_code == 200
    mock_redis_service.get_attempts_by_user.assert_awaited_once_with(user_id=1)


@pytest.mark.anyio
async def test_export_user_attempts(
    export_service, mock_redis_service, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    fake_attempt_1 = QuizAttemptResponse(
        id=1,
        quiz_id=1,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    fake_attempt_2 = QuizAttemptResponse(
        id=2,
        quiz_id=2,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    mock_redis_service.get_attempts_by_user_and_company.return_value = [
        fake_attempt_1,
        fake_attempt_2,
    ]

    response = await export_service.get_user_attempts(
        requester_id=user.id,
        user_id=user.id,
        company_id=company.id,
        export_format="json",
    )

    assert response.status_code == 200
    mock_redis_service.get_attempts_by_user_and_company.assert_awaited_once_with(
        user_id=user.id, company_id=company.id
    )


@pytest.mark.anyio
async def test_export_user_attempts_no_permission(
    export_service, membership_service, mock_redis_service, create_user, create_company
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    other_user = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=other_user.id, company_id=company.id), owner.id
    )
    await membership_service.respond_to_invitation(
        other_user.id,
        MembershipUpdateStatus(
            user_id=other_user.id,
            company_id=company.id,
            status=MembershipStatus.ACCEPTED,
        ),
    )

    fake_attempt_1 = QuizAttemptResponse(
        id=1,
        quiz_id=1,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    fake_attempt_2 = QuizAttemptResponse(
        id=2,
        quiz_id=2,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    mock_redis_service.get_attempts_by_user_and_company.return_value = [
        fake_attempt_1,
        fake_attempt_2,
    ]

    with pytest.raises(PermissionDeniedError):
        await export_service.get_user_attempts(
            requester_id=other_user.id,
            user_id=other_user.id,
            company_id=company.id,
            export_format="json",
        )


@pytest.mark.anyio
async def test_export_attempts_in_company(
    export_service, mock_redis_service, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    fake_attempt_1 = QuizAttemptResponse(
        id=1,
        quiz_id=1,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    fake_attempt_2 = QuizAttemptResponse(
        id=2,
        quiz_id=2,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    mock_redis_service.get_attempts_by_company.return_value = [
        fake_attempt_1,
        fake_attempt_2,
    ]

    response = await export_service.get_company_attempts(
        requester_id=user.id, company_id=company.id, export_format="json"
    )

    assert response.status_code == 200
    mock_redis_service.get_attempts_by_company.assert_awaited_once_with(
        company_id=company.id
    )


@pytest.mark.anyio
async def test_export_attempts_in_company(
    export_service, mock_redis_service, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    fake_attempt_1 = QuizAttemptResponse(
        id=1,
        quiz_id=1,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    fake_attempt_2 = QuizAttemptResponse(
        id=2,
        quiz_id=2,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    mock_redis_service.get_attempts_by_company.return_value = [
        fake_attempt_1,
        fake_attempt_2,
    ]

    response = await export_service.get_company_attempts(
        requester_id=user.id, company_id=company.id, export_format="json"
    )

    assert response.status_code == 200
    mock_redis_service.get_attempts_by_company.assert_awaited_once_with(
        company_id=company.id
    )


@pytest.mark.anyio
async def test_export_quiz_attempts(
    export_service, mock_redis_service, create_user, create_company, quiz_service
):
    user = await create_user()
    company = await create_company(owner_id=user.id)
    quiz_data = generate_quiz_data()

    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=quiz_data
    )

    fake_attempt_1 = QuizAttemptResponse(
        id=1,
        quiz_id=1,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    fake_attempt_2 = QuizAttemptResponse(
        id=2,
        quiz_id=2,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )
    mock_redis_service.get_attempts_by_quiz_and_company.return_value = [
        fake_attempt_1,
        fake_attempt_2,
    ]

    response = await export_service.get_quiz_attempts(
        quiz_id=quiz.id,
        requester_id=user.id,
        company_id=company.id,
        export_format="json",
    )

    assert response.status_code == 200
    mock_redis_service.get_attempts_by_quiz_and_company.assert_awaited_once_with(
        quiz_id=quiz.id, company_id=company.id
    )
