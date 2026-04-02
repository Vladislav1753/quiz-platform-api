from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
from app.schemas.answer import (
    Answer,
    AnswerPublicResponse,
)


class Question(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    answers: list[Answer] = Field(min_length=2, max_length=4)

    @field_validator("answers")
    @classmethod
    def check_correct_answer(cls, answers: list[Answer]):
        for answer in answers:
            if answer.correct:
                return answers
        raise ValueError

    model_config = ConfigDict(from_attributes=True)


CreateQuestion = Question


class UpdateQuestion(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    model_config = ConfigDict(from_attributes=True)


class QuestionResponse(BaseModel):
    id: int
    title: str
    answers: list[AnswerPublicResponse]
    model_config = {"from_attributes": True}
