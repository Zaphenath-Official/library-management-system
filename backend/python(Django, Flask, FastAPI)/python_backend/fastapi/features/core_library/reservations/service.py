
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Reservation, ReservationStatus
from ..books import get_book_by_id
from ..members import get_member_by_id, check_member_active


RESERVATION_HOLD_HOURS = 48


async def create_reservation(
    db: AsyncSession,
    book_id: int,
    member_id: int
):
    await expire_ready_reservations(db, book_id)
    book = await get_book_by_id(book_id, db)

    if book is None:
        return {"error": "Book doesn't exist"}

    member = await get_member_by_id(member_id, db)

    if member is None:
        return {"error": "Member doesn't exist"}

    if not await check_member_active(member_id, db):
        return {"error": "Member is inactive"}

    if book.available_copies > 0:
        return {"error": "Book is available; borrow it instead"}

    existing = await db.execute(
        select(Reservation).where(
            Reservation.book_id == book_id,
            Reservation.member_id == member_id,
            Reservation.status.in_([
                ReservationStatus.WAITING,
                ReservationStatus.READY
            ])
        )
    )

    if existing.scalar_one_or_none() is not None:
        return {"error": "You already have an active reservation for this book"}

    reservation = Reservation(
        book_id=book_id,
        member_id=member_id,
        status=ReservationStatus.WAITING
    )

    try:
        db.add(reservation)
        await db.commit()
        await db.refresh(reservation)
        return reservation
    except Exception:
        await db.rollback()
        raise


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
    limit: int = 20
):
    statement = (
        select(Reservation)
        .order_by(Reservation.reserved_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
    )

    result = await db.execute(statement)

    return result.scalars().all()



async def cancel_reservation(
    db: AsyncSession,
    reservation_id: int
):
    reservation = await get_reservation(db, reservation_id)
    book = None

    if reservation is None:
        return None

    if reservation.status in (
        ReservationStatus.CANCELLED,
        ReservationStatus.FULFILLED
    ):
        return {"error": "Reservation cannot be cancelled"}

    try:
        # Release the held copy if this reservation was READY
        if reservation.status == ReservationStatus.READY:
            book = await get_book_by_id(reservation.book_id, db)

            if book is not None:
                book.available_copies = min(
                    book.available_copies + 1,
                    book.total_copies
                )

        reservation.status = ReservationStatus.CANCELLED
        reservation.expires_at = None

        # Give the released copy to the next waiting member
        if reservation.status == ReservationStatus.CANCELLED and book is not None:
            await allocate_next_reservation(db, reservation.book_id)

        await db.commit()
        await db.refresh(reservation)

        return reservation

    except Exception:
        await db.rollback()
        raise



async def allocate_next_reservation(
    db: AsyncSession,
    book_id: int
):
    """
    Allocate an available book to the earliest waiting reservation.
    """

    # Find the earliest waiting reservation
    result = await db.execute(
        select(Reservation)
        .where(
            Reservation.book_id == book_id,
            Reservation.status == ReservationStatus.WAITING
        )
        .order_by(Reservation.reserved_at.asc(), Reservation.id.asc())
        .limit(1)
    )

    reservation = result.scalar_one_or_none()

    if reservation is None:
        return None

    book = await get_book_by_id(book_id, db)

    if book is None or book.available_copies < 1:
        return None

    # Hold one available copy for this member
    book.available_copies -= 1

    reservation.status = ReservationStatus.READY
    reservation.expires_at = (
        datetime.now(timezone.utc)
        + timedelta(hours=RESERVATION_HOLD_HOURS)
    )

    await db.flush()

    return reservation


async def expire_ready_reservations(
    db: AsyncSession,
    book_id: int | None = None
):
    """
    Cancel expired READY reservations and release their held copies.
    Then allocate released copies to the next waiting members.
    """

    now = datetime.now(timezone.utc)

    statement = select(Reservation).where(
        Reservation.status == ReservationStatus.READY,
        Reservation.expires_at.is_not(None),
        Reservation.expires_at <= now
    )

    if book_id is not None:
        statement = statement.where(
            Reservation.book_id == book_id
        )

    result = await db.execute(statement)
    expired_reservations = result.scalars().all()

    affected_book_ids = set()

    for reservation in expired_reservations:
        book = await get_book_by_id(reservation.book_id, db)

        reservation.status = ReservationStatus.CANCELLED
        reservation.expires_at = None

        if book is not None:
            book.available_copies = min(
                book.available_copies + 1,
                book.total_copies
            )
            affected_book_ids.add(book.id)

    for affected_book_id in affected_book_ids:
        await allocate_next_reservation(db, affected_book_id)

    await db.flush()

    return len(expired_reservations)
