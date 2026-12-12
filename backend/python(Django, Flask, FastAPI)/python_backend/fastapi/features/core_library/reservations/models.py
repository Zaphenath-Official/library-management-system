
from enum import Enum
from datetime import datetime

from sqlalchemy import (
    Integer,
    DateTime,
    ForeignKey,
    Enum as SQLAlchemyEnum,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from features.database.models.base import Base


class ReservationStatus(str, Enum):
    WAITING = "waiting"
    READY = "ready"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"


class Reservation(Base):
    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.id"), nullable=False
    )

    member_id: Mapped[int] = mapped_column(
        ForeignKey("members.id"), nullable=False
    )

    reserved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    status: Mapped[ReservationStatus] = mapped_column(
        SQLAlchemyEnum(
            ReservationStatus,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False
        ),
        default=ReservationStatus.WAITING,
        nullable=False
    )
