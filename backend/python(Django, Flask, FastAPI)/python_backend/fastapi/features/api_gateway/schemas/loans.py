from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LoanInput(BaseModel):
    book_id: int = Field(..., gt=0, alias="bookId")
    member_id: int = Field(..., gt=0, alias="memberId")

    model_config = ConfigDict(populate_by_name=True)


class LoanResponse(BaseModel):
    id: int
    book_id: int = Field(alias="bookId")
    member_id: int = Field(alias="memberId")
    borrowed_at: datetime = Field(default_factory=datetime.utcnow, alias="borrowedAt")
    due_date: date = Field(alias="dueDate")
    returned_at: datetime | None = Field(default=None, alias="returnedAt")
    renewal_count: int = Field(default=0, alias="renewalCount")
    status: Literal["active", "returned", "overdue"]

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


class PageMeta(BaseModel):
    page: int
    limit: int
    total: int


class LoanList(BaseModel):
    data: list[LoanResponse]
    meta: PageMeta