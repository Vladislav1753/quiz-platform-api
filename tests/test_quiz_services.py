import pytest
from datetime import datetime, timezone

from app.core.exceptions import (
    PermissionDeniedError,
    BadRequest,
    RedisCacheNotFoundError,
    MemberNotFoundError,
)
from app.models.membership import MembershipStatus
from app.schemas.answer import UpdateAnswer
from app.schemas.membership import MembershipBase, MembershipUpdateStatus
from app.schemas.question import UpdateQuestion
from app.schemas.quiz import UpdateQuiz
from app.schemas.quiz_attempt import QuizSubmission, SubmitAnswer, QuizAttemptResponse
from app.services.membership import MembershipService
from app.services.quiz import QuizService
from tests.utils import generate_quiz_data


@pytest.mark.anyio
async def test_create_quiz(quiz_service: QuizService, create_user, create_company):
    user = await create_user()
    company = await create_company(owner_id=user.id)
    quiz_data = generate_quiz_data()

    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=quiz_data
    )

    assert quiz.id is not None
    assert quiz.title == quiz_data.title
    assert len(quiz.questions) == 2
    assert quiz.company_id == company.id


@pytest.mark.anyio
async def test_create_quiz_permission_denied(
    quiz_service: QuizService,
    membership_service: MembershipService,
    create_user,
    create_company,
):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    other_user = await create_user()

    await membership_service.invite_user(
        MembershipBase(user_id=other_user.id, company_id=company.id), user.id
    )
    await membership_service.respond_to_invitation(
        other_user.id,
        MembershipUpdateStatus(
            user_id=other_user.id,
            company_id=company.id,
            status=MembershipStatus.ACCEPTED,
        ),
    )

    quiz_data = generate_quiz_data()

    with pytest.raises(PermissionDeniedError):
        await quiz_service.create_quiz(
            user_id=other_user.id, company_id=company.id, quiz=quiz_data
        )
    quizzes = await quiz_service.get_all_by_company(
        company_id=company.id, user_id=user.id
    )

    assert len(quizzes) == 0


@pytest.mark.anyio
async def test_delete_quiz(quiz_service: QuizService, create_user, create_company):
    user = await create_user()
    company = await create_company(owner_id=user.id)
    quiz_data = generate_quiz_data()

    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=quiz_data
    )

    result = await quiz_service.delete_quiz(
        user_id=user.id, company_id=company.id, quiz_id=quiz.id
    )

    assert result is True


@pytest.mark.anyio
async def test_delete_quiz_permission_denied(
    quiz_service: QuizService,
    membership_service: MembershipService,
    create_user,
    create_company,
):
    user = await create_user()
    other_user = await create_user()
    company = await create_company(owner_id=user.id)
    quiz_data = generate_quiz_data()

    await membership_service.invite_user(
        MembershipBase(user_id=other_user.id, company_id=company.id), user.id
    )
    await membership_service.respond_to_invitation(
        other_user.id,
        MembershipUpdateStatus(
            user_id=other_user.id,
            company_id=company.id,
            status=MembershipStatus.ACCEPTED,
        ),
    )

    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=quiz_data
    )

    with pytest.raises(PermissionDeniedError):
        await quiz_service.delete_quiz(
            user_id=other_user.id, company_id=company.id, quiz_id=quiz.id
        )


@pytest.mark.anyio
async def test_get_quiz(quiz_service: QuizService, create_user, create_company):
    user = await create_user()
    company = await create_company(owner_id=user.id)
    quiz_data = generate_quiz_data()

    new_quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=quiz_data
    )

    quiz = await quiz_service.get_quiz_by_id(quiz_id=new_quiz.id, user_id=user.id)

    assert quiz.id is not None
    assert quiz.id == new_quiz.id
    assert quiz.title == new_quiz.title
    assert quiz.company_id == new_quiz.company_id


@pytest.mark.anyio
async def test_get_all_by_company(
    quiz_service: QuizService, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    for _ in range(2):
        quiz_data = generate_quiz_data()
        await quiz_service.create_quiz(
            user_id=user.id, company_id=company.id, quiz=quiz_data
        )

    quizzes = await quiz_service.get_all_by_company(
        company_id=company.id, user_id=user.id, skip=0, limit=10
    )

    assert len(quizzes) == 2
    assert quizzes[0].company_id == company.id
    assert quizzes[1].company_id == company.id


@pytest.mark.anyio
async def test_update_quiz(quiz_service: QuizService, create_user, create_company):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=generate_quiz_data()
    )

    updated_quiz = await quiz_service.update_quiz(
        company_id=company.id,
        user_id=user.id,
        quiz_id=quiz.id,
        quiz_in=UpdateQuiz(
            title="Changed Quiz", description="Changed description", frequency=12
        ),
    )

    assert updated_quiz.title == "Changed Quiz"
    assert updated_quiz.description == "Changed description"
    assert updated_quiz.frequency == 12

    q1_id = quiz.questions[0].id
    q2_id = quiz.questions[1].id

    updated_q1 = await quiz_service.update_question(
        user_id=user.id,
        question_id=q1_id,
        question_in=UpdateQuestion(title="Question 1 changed"),
    )
    updated_q2 = await quiz_service.update_question(
        user_id=user.id,
        question_id=q2_id,
        question_in=UpdateQuestion(title="Question 2 changed"),
    )

    assert updated_q1.title == "Question 1 changed"
    assert updated_q2.title == "Question 2 changed"

    a1_id = quiz.questions[0].answers[0].id
    updated_a1 = await quiz_service.update_answer(
        user_id=user.id,
        answer_id=a1_id,
        answer_in=UpdateAnswer(answer="Option A changed"),
    )

    assert updated_a1.answer == "Option A changed"


@pytest.mark.anyio
async def test_update_quiz_no_permission(
    quiz_service: QuizService, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)
    other_user = await create_user()
    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=generate_quiz_data()
    )

    with pytest.raises(MemberNotFoundError):
        await quiz_service.update_quiz(
            company_id=company.id,
            user_id=other_user.id,
            quiz_id=quiz.id,
            quiz_in=UpdateQuiz(
                title="Changed Quiz", description="Changed description", frequency=12
            ),
        )


@pytest.mark.anyio
async def test_submit_quiz(quiz_service: QuizService, create_user, create_company):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=generate_quiz_data()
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

    result = await quiz_service.submit_quiz(
        user_id=user.id, quiz_id=quiz.id, company_id=company.id, quiz_attempt=submission
    )

    assert result.id is not None
    assert result.quiz_id == quiz.id
    assert result.user_id == user.id
    assert result.company_id == company.id
    assert result.took_at is not None
    assert result.score == 1.0
    assert len(result.answers) == 2


@pytest.mark.anyio
async def test_submit_quiz_no_permission(
    quiz_service: QuizService, create_user, create_company
):
    owner = await create_user()
    other_user = await create_user()
    company = await create_company(owner_id=owner.id)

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

    with pytest.raises(MemberNotFoundError):
        await quiz_service.submit_quiz(
            user_id=other_user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=submission,
        )


@pytest.mark.anyio
async def test_submit_quiz_wrong_answer_for_question(
    quiz_service: QuizService, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=generate_quiz_data()
    )

    # answer from question 2 submitted for question 1
    submission = QuizSubmission(
        answers=[
            SubmitAnswer(
                question_id=quiz.questions[0].id,
                answer_id=quiz.questions[1].answers[0].id,
            ),
            SubmitAnswer(
                question_id=quiz.questions[1].id,
                answer_id=quiz.questions[1].answers[1].id,
            ),
        ]
    )

    with pytest.raises(BadRequest):
        await quiz_service.submit_quiz(
            user_id=user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=submission,
        )


@pytest.mark.anyio
async def test_submit_quiz_wrong_score(
    quiz_service: QuizService, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=generate_quiz_data()
    )

    submission = QuizSubmission(
        answers=[
            SubmitAnswer(
                question_id=quiz.questions[0].id,
                answer_id=quiz.questions[0].answers[1].id,
            ),
            SubmitAnswer(
                question_id=quiz.questions[1].id,
                answer_id=quiz.questions[1].answers[0].id,
            ),
        ]
    )

    result = await quiz_service.submit_quiz(
        user_id=user.id, quiz_id=quiz.id, company_id=company.id, quiz_attempt=submission
    )

    assert result.score == 0.0


@pytest.mark.anyio
async def test_count_score_in_company(
    quiz_service: QuizService, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=generate_quiz_data()
    )

    all_correct = QuizSubmission(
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
    all_wrong = QuizSubmission(
        answers=[
            SubmitAnswer(
                question_id=quiz.questions[0].id,
                answer_id=quiz.questions[0].answers[1].id,
            ),
            SubmitAnswer(
                question_id=quiz.questions[1].id,
                answer_id=quiz.questions[1].answers[0].id,
            ),
        ]
    )

    await quiz_service.submit_quiz(
        user_id=user.id,
        quiz_id=quiz.id,
        company_id=company.id,
        quiz_attempt=all_correct,
    )
    await quiz_service.submit_quiz(
        user_id=user.id, quiz_id=quiz.id, company_id=company.id, quiz_attempt=all_wrong
    )

    score = await quiz_service.count_score_in_company(
        user_id=user.id, company_id=company.id
    )
    assert score == 0.5


@pytest.mark.anyio
async def test_count_scores_in_all_quizzes(
    quiz_service: QuizService, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)

    for _ in range(3):
        quiz = await quiz_service.create_quiz(
            user_id=user.id, company_id=company.id, quiz=generate_quiz_data()
        )

        all_correct = QuizSubmission(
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
        all_wrong = QuizSubmission(
            answers=[
                SubmitAnswer(
                    question_id=quiz.questions[0].id,
                    answer_id=quiz.questions[0].answers[1].id,
                ),
                SubmitAnswer(
                    question_id=quiz.questions[1].id,
                    answer_id=quiz.questions[1].answers[0].id,
                ),
            ]
        )

        await quiz_service.submit_quiz(
            user_id=user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=all_correct,
        )
        await quiz_service.submit_quiz(
            user_id=user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=all_wrong,
        )

    quiz_summaries = await quiz_service.count_scores_in_all_quizzes(user_id=user.id)
    assert len(quiz_summaries) == 3
    assert quiz_summaries[0].average_score == 0.5
    assert quiz_summaries[0].attempts_count == 2


@pytest.mark.anyio
async def test_get_member_scores(
    quiz_service: QuizService,
    membership_service: MembershipService,
    create_user,
    create_company,
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)
    quiz = await quiz_service.create_quiz(
        user_id=owner.id, company_id=company.id, quiz=generate_quiz_data()
    )

    for _ in range(3):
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

        all_correct = QuizSubmission(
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
        all_wrong = QuizSubmission(
            answers=[
                SubmitAnswer(
                    question_id=quiz.questions[0].id,
                    answer_id=quiz.questions[0].answers[1].id,
                ),
                SubmitAnswer(
                    question_id=quiz.questions[1].id,
                    answer_id=quiz.questions[1].answers[0].id,
                ),
            ]
        )
        await quiz_service.submit_quiz(
            user_id=user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=all_correct,
        )
        await quiz_service.submit_quiz(
            user_id=user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=all_wrong,
        )

    member_scores = await quiz_service.get_member_scores(
        requester_id=owner.id, company_id=company.id
    )
    assert len(member_scores) == 3
    assert member_scores[0].average_score == 0.5


@pytest.mark.anyio
async def test_get_user_scores(
    quiz_service: QuizService,
    membership_service: MembershipService,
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

    for _ in range(3):
        quiz = await quiz_service.create_quiz(
            user_id=owner.id, company_id=company.id, quiz=generate_quiz_data()
        )

        all_correct = QuizSubmission(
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
        all_wrong = QuizSubmission(
            answers=[
                SubmitAnswer(
                    question_id=quiz.questions[0].id,
                    answer_id=quiz.questions[0].answers[1].id,
                ),
                SubmitAnswer(
                    question_id=quiz.questions[1].id,
                    answer_id=quiz.questions[1].answers[0].id,
                ),
            ]
        )
        await quiz_service.submit_quiz(
            user_id=user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=all_correct,
        )
        await quiz_service.submit_quiz(
            user_id=user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=all_wrong,
        )

    user_scores = await quiz_service.get_user_scores(
        requester_id=owner.id, user_id=user.id, company_id=company.id
    )
    assert len(user_scores) == 3
    assert user_scores[0].average_score == 0.5


@pytest.mark.anyio
async def test_get_users_last_attempts(
    quiz_service: QuizService,
    membership_service: MembershipService,
    create_user,
    create_company,
):
    owner = await create_user()
    company = await create_company(owner_id=owner.id)

    quiz = await quiz_service.create_quiz(
        user_id=owner.id, company_id=company.id, quiz=generate_quiz_data()
    )

    for _ in range(3):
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

        all_correct = QuizSubmission(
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
        all_wrong = QuizSubmission(
            answers=[
                SubmitAnswer(
                    question_id=quiz.questions[0].id,
                    answer_id=quiz.questions[0].answers[1].id,
                ),
                SubmitAnswer(
                    question_id=quiz.questions[1].id,
                    answer_id=quiz.questions[1].answers[0].id,
                ),
            ]
        )
        await quiz_service.submit_quiz(
            user_id=user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=all_correct,
        )
        await quiz_service.submit_quiz(
            user_id=user.id,
            quiz_id=quiz.id,
            company_id=company.id,
            quiz_attempt=all_wrong,
        )

    user_last_attempts = await quiz_service.get_users_last_attempts(
        requester_id=owner.id, company_id=company.id
    )
    assert len(user_last_attempts) == 4


@pytest.mark.anyio
async def test_count_score_global(
    quiz_service: QuizService, create_user, create_company
):
    user = await create_user()
    company1 = await create_company(owner_id=user.id)
    company2 = await create_company(owner_id=user.id)

    quiz1 = await quiz_service.create_quiz(
        user_id=user.id, company_id=company1.id, quiz=generate_quiz_data()
    )
    quiz2 = await quiz_service.create_quiz(
        user_id=user.id, company_id=company2.id, quiz=generate_quiz_data()
    )

    all_correct = lambda q: QuizSubmission(
        answers=[
            SubmitAnswer(
                question_id=q.questions[0].id, answer_id=q.questions[0].answers[0].id
            ),
            SubmitAnswer(
                question_id=q.questions[1].id, answer_id=q.questions[1].answers[1].id
            ),
        ]
    )

    await quiz_service.submit_quiz(
        user_id=user.id,
        quiz_id=quiz1.id,
        company_id=company1.id,
        quiz_attempt=all_correct(quiz1),
    )
    await quiz_service.submit_quiz(
        user_id=user.id,
        quiz_id=quiz2.id,
        company_id=company2.id,
        quiz_attempt=all_correct(quiz2),
    )

    score = await quiz_service.count_score_global(user_id=user.id)
    assert score == 1.0


@pytest.mark.anyio
async def test_get_attempt_cache_hit(quiz_service, mock_redis_service):
    cached = QuizAttemptResponse(
        id=999,
        quiz_id=1,
        user_id=1,
        company_id=1,
        took_at=datetime.now(timezone.utc),
        score=1.0,
        answers=[],
    )

    mock_redis_service.get_quiz_attempt.side_effect = None
    mock_redis_service.get_quiz_attempt.return_value = cached

    result = await quiz_service.get_attempt_by_id(attempt_id=999, user_id=1)

    assert result == cached
    mock_redis_service.get_quiz_attempt.assert_awaited_once_with(999)


@pytest.mark.anyio
async def test_get_attempt_cache_miss(
    quiz_service, mock_redis_service, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)
    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=generate_quiz_data()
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
    attempt = await quiz_service.submit_quiz(
        user_id=user.id, quiz_id=quiz.id, company_id=company.id, quiz_attempt=submission
    )

    mock_redis_service.get_quiz_attempt.side_effect = RedisCacheNotFoundError(
        key=f"quiz_attempt:{attempt.id}"
    )

    result = await quiz_service.get_attempt_by_id(
        attempt_id=attempt.id, user_id=user.id
    )

    assert result.id == attempt.id
    assert result.score == attempt.score


@pytest.mark.anyio
async def test_submit_quiz_stores_in_redis(
    quiz_service, mock_redis_service, create_user, create_company
):
    user = await create_user()
    company = await create_company(owner_id=user.id)
    quiz = await quiz_service.create_quiz(
        user_id=user.id, company_id=company.id, quiz=generate_quiz_data()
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
    result = await quiz_service.submit_quiz(
        user_id=user.id,
        quiz_id=quiz.id,
        company_id=company.id,
        quiz_attempt=submission,
    )

    mock_redis_service.store_quiz_attempt.assert_awaited_once_with(result)
