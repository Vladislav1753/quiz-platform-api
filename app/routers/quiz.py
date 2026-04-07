import logging
from typing import Annotated
from http import HTTPStatus
from fastapi import APIRouter, Depends

from app.schemas.quiz import CreateQuiz, UpdateQuiz, QuizResponse
from app.schemas.question import CreateQuestion, QuestionResponse
from app.schemas.quiz_attempt import (
    QuizSubmission,
    QuizAttemptResponse,
    QuizScoreSummary,
    QuizScoreTrend,
    MemberLastAttempt,
    UserScoreTrend,
)
from app.schemas.user import UsersDetail
from app.services.quiz import QuizService
from app.api.dependencies import get_quiz_service
from app.api.dependencies import get_current_user

logger = logging.getLogger(__name__)

quizzes_router = APIRouter(prefix="/quizzes", tags=["quizzes"])


@quizzes_router.post(
    "/company/{company_id}", status_code=HTTPStatus.CREATED, response_model=QuizResponse
)
async def create(
    quiz: CreateQuiz,
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> QuizResponse:
    return await service.create_quiz(
        user_id=current_user.id, company_id=company_id, quiz=quiz
    )


@quizzes_router.post(
    "/company/{company_id}/quiz/{quiz_id}/submit",
    status_code=HTTPStatus.OK,
    response_model=QuizAttemptResponse,
)
async def submit_quiz(
    company_id: int,
    quiz_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    quiz_attempt: QuizSubmission,
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> QuizAttemptResponse:
    return await service.submit_quiz(
        user_id=current_user.id,
        quiz_id=quiz_id,
        company_id=company_id,
        quiz_attempt=quiz_attempt,
    )


@quizzes_router.get(
    "/attempts/{attempt_id}",
    status_code=HTTPStatus.OK,
    response_model=QuizAttemptResponse,
)
async def get_quiz_attempt(
    attempt_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> QuizAttemptResponse:
    return await service.get_attempt_by_id(
        attempt_id=attempt_id, user_id=current_user.id
    )


@quizzes_router.get(
    "/company/{company_id}/user/score",
    status_code=HTTPStatus.OK,
    response_model=float,
)
async def get_score_in_company(
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> float:
    return await service.count_score_in_company(
        user_id=current_user.id,
        company_id=company_id,
    )


@quizzes_router.get(
    "/user/score",
    status_code=HTTPStatus.OK,
    response_model=float,
)
async def get_global_score(
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> float:
    return await service.count_score_global(
        user_id=current_user.id,
    )


@quizzes_router.get("/me/scores", response_model=list[QuizScoreSummary])
async def get_my_quiz_scores(
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
):
    return await service.count_scores_in_all_quizzes(user_id=current_user.id)


# same data, front-end just takes last_taken
@quizzes_router.get("/me/last-completions", response_model=list[QuizScoreSummary])
async def get_my_last_completions(
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
):
    return await service.count_scores_in_all_quizzes(user_id=current_user.id)


@quizzes_router.get(
    "/company/{company_id}/members/scores", response_model=list[UserScoreTrend]
)
async def get_member_scores(
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
):
    return await service.get_member_scores(
        requester_id=current_user.id, company_id=company_id
    )


@quizzes_router.get(
    "/company/{company_id}/member/scores", response_model=list[QuizScoreTrend]
)
async def get_user_scores(
    user_id: int,
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
):
    return await service.get_user_scores(
        requester_id=current_user.id, user_id=user_id, company_id=company_id
    )


@quizzes_router.get(
    "/company/{company_id}/members/last-attempts",
    response_model=list[MemberLastAttempt],
)
async def get_users_last_attempts(
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
):
    return await service.get_users_last_attempts(
        requester_id=current_user.id, company_id=company_id
    )


@quizzes_router.get(
    "/{quiz_id}", status_code=HTTPStatus.OK, response_model=QuizResponse
)
async def get(
    quiz_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> QuizResponse:
    return await service.get_quiz_by_id(quiz_id, current_user.id)


@quizzes_router.get(
    "/company/{company_id}",
    status_code=HTTPStatus.OK,
    response_model=list[QuizResponse],
)
async def get_by_company(
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
    skip: int = 0,
    limit: int = 10,
) -> list[QuizResponse]:
    return await service.get_all_by_company(
        company_id=company_id, user_id=current_user.id, skip=skip, limit=limit
    )


@quizzes_router.patch(
    "/company/{company_id}/quiz/{quiz_id}",
    status_code=HTTPStatus.OK,
    response_model=QuizResponse,
)
async def update(
    company_id: int,
    quiz_id: int,
    quiz_in: UpdateQuiz,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> QuizResponse:
    return await service.update_quiz(
        company_id=company_id, user_id=current_user.id, quiz_id=quiz_id, quiz_in=quiz_in
    )


@quizzes_router.delete(
    "/company/{company_id}/quiz/{quiz_id}", status_code=HTTPStatus.NO_CONTENT
)
async def delete(
    quiz_id: int,
    company_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
):
    await service.delete_quiz(
        user_id=current_user.id, company_id=company_id, quiz_id=quiz_id
    )
    return


@quizzes_router.post(
    "/{quiz_id}/questions",
    status_code=HTTPStatus.CREATED,
    response_model=QuestionResponse,
)
async def add_question(
    quiz_id: int,
    question: CreateQuestion,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> QuestionResponse:
    return await service.add_question(
        user_id=current_user.id, quiz_id=quiz_id, question_in=question
    )
