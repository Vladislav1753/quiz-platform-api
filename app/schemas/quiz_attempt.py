from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from app.schemas.question import Question, QuestionResponse


class SubmitAnswer(BaseModel):
    question_id: int
    answer_id: int


class UserAnswerResponse(BaseModel):
    question_id: int
    answer_id: int
    correct: bool

    model_config = {"from_attributes": True}


class QuizSubmission(BaseModel):
    answers: list[SubmitAnswer]


class QuizAttemptResponse(BaseModel):
    id: int
    quiz_id: int
    user_id: int
    company_id: int
    took_at: datetime
    score: float
    answers: list[UserAnswerResponse]

    model_config = {"from_attributes": True}
