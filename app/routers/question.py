from typing import Annotated
from http import HTTPStatus
from fastapi import APIRouter, Depends

from app.schemas.answer import Answer, UpdateAnswer, AnswerResponse
from app.schemas.question import UpdateQuestion, QuestionResponse
from app.schemas.user import UsersDetail
from app.services.quiz import QuizService
from app.api.dependencies import get_quiz_service, get_current_user

questions_router = APIRouter(prefix="/questions", tags=["questions"])


@questions_router.patch(
    "/{question_id}", status_code=HTTPStatus.OK, response_model=QuestionResponse
)
async def update_question(
    question_id: int,
    question_in: UpdateQuestion,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> QuestionResponse:
    return await service.update_question(
        user_id=current_user.id, question_id=question_id, question_in=question_in
    )


@questions_router.delete("/{question_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_question(
    question_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
):
    await service.delete_question(user_id=current_user.id, question_id=question_id)
    return


@questions_router.post(
    "/{question_id}/answers",
    status_code=HTTPStatus.CREATED,
    response_model=AnswerResponse,
)
async def add_answer(
    question_id: int,
    answer_in: Answer,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> AnswerResponse:
    return await service.add_answer(
        user_id=current_user.id, question_id=question_id, answer_in=answer_in
    )
