
from datetime import datetime, timedelta, timezone

from .models import ReservationStatus
from ..books import get_book_by_id
from ..members import get_member_by_id, check_member_active


RESERVATION_HOLD_HOURS = 48

# Temporary in-memory reservation storage
MOCK_RESERVATIONS = []
NEXT_RESERVATION_ID = 1


async def create_reservation(
    db,
    book_id: int,
    member_id: int
):
    global NEXT_RESERVATION_ID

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

    for reservation in MOCK_RESERVATIONS:
        if (
            reservation["book_id"] == book_id
            and reservation["member_id"] == member_id
            and reservation["status"] in (
                ReservationStatus.WAITING,
                ReservationStatus.READY
            )
        ):
            return {
                "error": "You already have an active reservation for this book"
            }

    reservation = {
        "id": NEXT_RESERVATION_ID,
        "book_id": book_id,
        "member_id": member_id,
        "reserved_at": datetime.now(timezone.utc),
        "expires_at": None,
        "status": ReservationStatus.WAITING
    }

    MOCK_RESERVATIONS.append(reservation)
    NEXT_RESERVATION_ID += 1

    return reservation


async def get_reservation(db, reservation_id: int):
    for reservation in MOCK_RESERVATIONS:
        if reservation["id"] == reservation_id:
            return reservation

    return None


async def get_reservations(
    db,
    page: int = 1,
    limit: int = 20
):
    reservations = sorted(
        MOCK_RESERVATIONS,
        key=lambda item: item["reserved_at"],
        reverse=True
    )

    start = (page - 1) * limit

    return reservations[start:start + limit]


def count_reservations():
    return len(MOCK_RESERVATIONS)


async def cancel_reservation(db, reservation_id: int):
    reservation = await get_reservation(db, reservation_id)

    if reservation is None:
        return None

    if reservation["status"] in (
        ReservationStatus.CANCELLED,
        ReservationStatus.FULFILLED
    ):
        return {"error": "Reservation cannot be cancelled"}

    book = None

    if reservation["status"] == ReservationStatus.READY:
        book = await get_book_by_id(
            reservation["book_id"], db
        )

        if book is not None:
            book.available_copies = min(
                book.available_copies + 1,
                book.total_copies
            )

    reservation["status"] = ReservationStatus.CANCELLED
    reservation["expires_at"] = None

    if book is not None:
        await allocate_next_reservation(
            db, reservation["book_id"]
        )

    await db.commit()

    return reservation


async def allocate_next_reservation(db, book_id: int):
    waiting = [
        reservation
        for reservation in MOCK_RESERVATIONS
        if (
            reservation["book_id"] == book_id
            and reservation["status"] == ReservationStatus.WAITING
        )
    ]

    if not waiting:
        return None

    reservation = min(
        waiting,
        key=lambda item: (
            item["reserved_at"],
            item["id"]
        )
    )

    book = await get_book_by_id(book_id, db)

    if book is None or book.available_copies < 1:
        return None

    book.available_copies -= 1

    reservation["status"] = ReservationStatus.READY
    reservation["expires_at"] = (
        datetime.now(timezone.utc)
        + timedelta(hours=RESERVATION_HOLD_HOURS)
    )

    await db.flush()

    return reservation


async def expire_ready_reservations(
    db,
    book_id: int | None = None
):
    now = datetime.now(timezone.utc)
    affected_book_ids = set()
    expired_count = 0

    for reservation in MOCK_RESERVATIONS:
        if reservation["status"] != ReservationStatus.READY:
            continue

        if reservation["expires_at"] is None:
            continue

        if reservation["expires_at"] > now:
            continue

        if (
            book_id is not None
            and reservation["book_id"] != book_id
        ):
            continue

        book = await get_book_by_id(
            reservation["book_id"], db
        )

        reservation["status"] = ReservationStatus.CANCELLED
        reservation["expires_at"] = None
        expired_count += 1

        if book is not None:
            book.available_copies = min(
                book.available_copies + 1,
                book.total_copies
            )
            affected_book_ids.add(book.id)

    for affected_book_id in affected_book_ids:
        await allocate_next_reservation(
            db, affected_book_id
        )

    await db.flush()

    return expired_count
