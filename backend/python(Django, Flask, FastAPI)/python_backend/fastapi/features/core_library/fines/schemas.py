
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class FineReason(str, Enum):
    OVERDUE = "overdue"
    DAMAGE = "damage"


class FineStatus(str, Enum):
    UNPAID = "unpaid"
    PAID = "paid"


class FineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    loanId: int = Field(validation_alias="loan_id")
    memberId: int = Field(validation_alias="member_id")
    amount: float
    reason: FineReason
    status: FineStatus
    issuedAt: datetime = Field(validation_alias="issued_at")
    paidAt: datetime | None = Field(validation_alias="paid_at")
    mpesaReceipt: str | None = Field(validation_alias="mpesa_receipt")


class FinePaymentInput(BaseModel):
    mpesaReceipt: str | None = None


class FineCalculationInput(BaseModel):
    loanId: int


class FineCalculationResponse(BaseModel):
    loanId: int
    daysOverdue: int
    amount: float


class PageMeta(BaseModel):
    page: int
    limit: int
    total: int


class FineList(BaseModel):
    data: list[FineResponse]
    meta: PageMeta
