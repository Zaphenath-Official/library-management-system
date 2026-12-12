
from enum import Enum

from sqlalchemy import Column, Integer, DateTime, Enum as SQLAlchemyEnum
from sqlalchemy.sql import func

from features.database.connection import Base


class ReservationStatus(str, Enum):
    WAITING = "waiting"
    READY = "ready"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, nullable=False)
    member_id = Column(Integer, nullable=False)

    reserved_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    expires_at = Column(DateTime(timezone=True), nullable=True)

    status = Column(
        SQLAlchemyEnum(
            ReservationStatus,
            values_callable=lambda enum: [item.value for item in enum],
            native_enum=False
        ),
        default=ReservationStatus.WAITING,
        nullable=False
    )
