
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Reservation, ReservationStatus


async def create_reservation(
    db: AsyncSession,
    book_id: int,
    member_id: int
):
    reservation = Reservation(
        book_id=book_id,
        member_id=member_id,
        status=ReservationStatus.WAITING
    )

    db.add(reservation)
    await db.commit()
    await db.refresh(reservation)

    return reservation


async def get_reservation(
    db: AsyncSession,
    reservation_id: int
):
    result = await db.execute(
        select(Reservation).where(
            Reservation.id == reservation_id
        )
    )

    return result.scalar_one_or_none()


async def get_reservations(
    db: AsyncSession,
    page: int = 1,
    limit: int = 10
):
    statement = (
        select(Reservation)
        .offset((page - 1) * limit)
        .limit(limit)
        .order_by(Reservation.reserved_at.desc())
    )

    result = await db.execute(statement)

    return result.scalars().all()


async def cancel_reservation(
    db: AsyncSession,
    reservation_id: int
):
    reservation = await get_reservation(db, reservation_id)

    if reservation is None:
        return None

    reservation.status = ReservationStatus.CANCELLED

    await db.commit()
    await db.refresh(reservation)

    return reservation
