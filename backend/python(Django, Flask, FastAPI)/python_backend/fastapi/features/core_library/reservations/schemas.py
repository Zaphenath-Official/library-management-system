
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class ReservationStatus(str, Enum):
    WAITING = "waiting"
    READY = "ready"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"


class ReservationInput(BaseModel):
    bookId: int
    memberId: int


class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: int
    bookId: int = Field(validation_alias="book_id")
    memberId: int = Field(validation_alias="member_id")
    reservedAt: datetime = Field(validation_alias="reserved_at")
    expiresAt: datetime | None = Field(validation_alias="expires_at")
    status: ReservationStatus

class PageMeta(BaseModel):
    page: int
    limit: int
    total: int


class ReservationList(BaseModel):
    data: list[ReservationResponse]
    meta: PageMeta
