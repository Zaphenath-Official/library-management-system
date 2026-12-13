
from datetime import datetime

from pydantic import BaseModel, Field
from typing import Literal


class NotificationInput(BaseModel):
    member_id: int = Field(alias="memberId", gt=0)
    channel: str = Field(pattern=r"^(email|sms)$")
    subject: str | None = Field(default=None, max_length=200)
    message: str = Field(..., min_length=1)

    model_config = {"populate_by_name": True}


class EmailNotificationInput(BaseModel):
    member_id: int = Field(alias="memberId", ge=1)
    subject: str = Field(..., max_length=200)
    message: str = Field(..., min_length=1)

    model_config = {"populate_by_name": True}


class SmsNotificationInput(BaseModel):
    member_id: int = Field(alias="memberId", ge=1)
    message: str = Field(..., min_length=1)

    model_config = {"populate_by_name": True}


class NotificationResponse(BaseModel):
    id: int
    member_id: int = Field(alias="memberId")
    channel: str
    subject: str | None = None
    message: str
    status: Literal["pending", "sent", "failed"]
    sent_at: datetime | None = Field(default=None, alias="sentAt")

    model_config = {"populate_by_name": True}


class PageMeta(BaseModel):
    page: int
    limit: int
    total: int
    total_pages: int = Field(alias="totalPages")

    model_config = {"populate_by_name": True}


class NotificationList(BaseModel):
    data: list[NotificationResponse]
    meta: PageMeta
