from pydantic import BaseModel, EmailStr
from typing import Optional


class UserBase(BaseModel):
    username: str
    email: EmailStr


class SignUp(UserBase):
    password: str


class SignIn(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None


class UsersDetail(UserBase):
    id: int
    is_active: bool

    model_config = {"from_attributes": True}


class UsersList(UserBase):
    id: int
    model_config = {"from_attributes": True}
