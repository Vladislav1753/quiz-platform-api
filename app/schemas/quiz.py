from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from app.schemas.question import Question, QuestionResponse


class Quiz(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(max_length=1000)
    frequency: int = Field(gt=0)
    questions: list[Question] = Field(min_length=2)


class CreateQuiz(Quiz):
    pass


class UpdateQuiz(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    frequency: Optional[int] = Field(None, gt=0)


class QuizResponse(BaseModel):
    id: int
    company_id: int
    title: str
    description: str
    frequency: int
    questions: list[QuestionResponse]

    model_config = ConfigDict(from_attributes=True)
