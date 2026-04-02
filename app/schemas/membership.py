from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.models.membership import MembershipStatus


class MembershipBase(BaseModel):
    user_id: int
    company_id: int


class MembershipUpdateStatus(MembershipBase):
    status: MembershipStatus


class MembershipRead(MembershipBase):
    id: int
    status: MembershipStatus
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
