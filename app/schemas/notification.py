from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    message: str = Field(..., max_length=500)
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
