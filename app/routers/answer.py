from typing import Annotated
from http import HTTPStatus
from fastapi import APIRouter, Depends

from app.schemas.answer import UpdateAnswer, AnswerResponse
from app.schemas.user import UsersDetail
from app.services.quiz import QuizService
from app.api.dependencies import get_quiz_service, get_current_user

answers_router = APIRouter(prefix="/answers", tags=["answers"])


@answers_router.patch(
    "/{answer_id}", status_code=HTTPStatus.OK, response_model=AnswerResponse
)
async def update_answer(
    answer_id: int,
    answer_in: UpdateAnswer,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
) -> AnswerResponse:
    return await service.update_answer(
        user_id=current_user.id, answer_id=answer_id, answer_in=answer_in
    )


@answers_router.delete("/{answer_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_answer(
    answer_id: int,
    current_user: Annotated[UsersDetail, Depends(get_current_user)],
    service: Annotated[QuizService, Depends(get_quiz_service)],
):
    await service.delete_answer(user_id=current_user.id, answer_id=answer_id)
    return
