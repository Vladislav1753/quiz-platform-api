from datetime import datetime, date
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


class QuizScoreSummary(BaseModel):
    quiz_id: int
    average_score: float
    attempts_count: int
    first_taken: datetime
    last_taken: datetime


class WeeklyScore(BaseModel):
    week_start: date
    average_score: float


class MemberLastAttempt(BaseModel):
    user_id: int
    last_taken: datetime | None


class UserScoreTrend(BaseModel):
    user_id: int
    average_score: float
    weekly_trend: list[WeeklyScore]


class QuizScoreTrend(BaseModel):
    quiz_id: int
    average_score: float
    weekly_trend: list[WeeklyScore]
