
from enum import Enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    Numeric,
    DateTime,
    String,
    ForeignKey,
    Enum as SQLAlchemyEnum,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from features.database.models.base import Base


class FineReason(str, Enum):
    OVERDUE = "overdue"
    DAMAGE = "damage"


class FineStatus(str, Enum):
    UNPAID = "unpaid"
    PAID = "paid"


class Fine(Base):
    __tablename__ = "fines"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    loan_id: Mapped[int] = mapped_column(
        ForeignKey("loans.id"), nullable=False
    )

    member_id: Mapped[int] = mapped_column(
        ForeignKey("members.id"), nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    reason: Mapped[FineReason] = mapped_column(
        SQLAlchemyEnum(
            FineReason,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False
        ),
        nullable=False
    )

    status: Mapped[FineStatus] = mapped_column(
        SQLAlchemyEnum(
            FineStatus,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False
        ),
        default=FineStatus.UNPAID,
        nullable=False
    )

    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    paid_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    mpesa_receipt: Mapped[str | None] = mapped_column(
        String, nullable=True
    )
