import pytest
from app.schemas.answer import UpdateAnswer
from app.schemas.question import UpdateQuestion
from app.schemas.quiz import UpdateQuiz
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
