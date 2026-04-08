import pytest
from app.models.membership import MembershipStatus
from app.scheduler import check_quiz_completion_job
from app.schemas.membership import MembershipBase, MembershipUpdateStatus
from app.schemas.quiz_attempt import QuizSubmission, SubmitAnswer
from tests.utils import generate_quiz_data


@pytest.mark.anyio
async def test_scheduler_sends_notification_when_no_attempt(
    db_session,
    quiz_service,
    membership_service,
    notification_service,
    create_user,
    create_company,
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    await quiz_service.create_quiz(
        user_id=owner.id, company_id=company.id, quiz=generate_quiz_data()
    )
    user = await create_user()
    await membership_service.invite_user(
        MembershipBase(user_id=user.id, company_id=company.id), owner.id
    )
    await membership_service.respond_to_invitation(
        user.id,
        MembershipUpdateStatus(
            user_id=user.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )

    await check_quiz_completion_job(db_session)

    notifications = await notification_service.get_user_notifications(user_id=user.id)
    reminder = [n for n in notifications if "Don't forget" in n.message]
    assert len(reminder) == 1


@pytest.mark.anyio
async def test_scheduler_no_notification_when_recent_attempt(
    db_session,
    quiz_service,
    membership_service,
    notification_service,
    create_user,
    create_company,
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    user = await create_user()
    await membership_service.invite_user(
        MembershipBase(user_id=user.id, company_id=company.id), owner.id
    )
    await membership_service.respond_to_invitation(
        user.id,
        MembershipUpdateStatus(
            user_id=user.id, company_id=company.id, status=MembershipStatus.ACCEPTED
        ),
    )
    quiz = await quiz_service.create_quiz(
        user_id=owner.id, company_id=company.id, quiz=generate_quiz_data()
    )

    submission = QuizSubmission(
        answers=[
            SubmitAnswer(
                question_id=quiz.questions[0].id,
                answer_id=quiz.questions[0].answers[0].id,
            ),
            SubmitAnswer(
                question_id=quiz.questions[1].id,
                answer_id=quiz.questions[1].answers[1].id,
            ),
        ]
    )
    await quiz_service.submit_quiz(
        user_id=user.id,
        quiz_id=quiz.id,
        company_id=company.id,
        quiz_attempt=submission,
    )

    await check_quiz_completion_job(db_session)

    notifications = await notification_service.get_user_notifications(user_id=user.id)
    reminder = [n for n in notifications if "Don't forget" in n.message]
    assert len(reminder) == 0
