from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class CompanyBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    is_visible: Optional[bool] = True


class CompanyCreate(CompanyBase):
    pass


class CompanyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    is_visible: Optional[bool] = None


class CompanyDetail(CompanyBase):
    id: int
    owner_id: int
    model_config = ConfigDict(from_attributes=True)
