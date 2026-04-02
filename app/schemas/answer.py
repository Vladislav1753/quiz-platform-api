from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class Answer(BaseModel):
    answer: str = Field(min_length=1, max_length=255)
    correct: bool = Field(default=False)
    model_config = ConfigDict(from_attributes=True)


class UpdateAnswer(BaseModel):
    answer: Optional[str] = Field(None, min_length=1, max_length=255)
    correct: Optional[bool] = Field(None)
    model_config = ConfigDict(from_attributes=True)


class AnswerPublicResponse(BaseModel):
    id: int
    answer: str
    model_config = ConfigDict(from_attributes=True)


class AnswerResponse(BaseModel):
    id: int
    answer: str
    correct: bool
    model_config = ConfigDict(from_attributes=True)
