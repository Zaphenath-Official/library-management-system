
from datetime import datetime, timedelta, timezone

from .schemas import ReservationStatus
from ..books import get_book_by_id, increase_available_copies, decrease_available_copies
from ..members import get_member_by_id, check_member_active
from features.mock_data.repository import reservations, generate_id


RESERVATION_HOLD_HOURS = 48


async def create_reservation(book_id: int, member_id: int):
    await expire_ready_reservations(book_id)

    book = await get_book_by_id(book_id)

    if book is None:
        return {"error": "Book doesn't exist"}

    member = await get_member_by_id(member_id)

    if member is None:
        return {"error": "Member doesn't exist"}

    if not await check_member_active(member_id):
        return {"error": "Member is inactive"}

    if book["available_copies"] > 0:
        return {"error": "Book is available; borrow it instead"}

    for reservation in reservations.values():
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
        "id": generate_id("reservation"),
        "book_id": book_id,
        "member_id": member_id,
        "reserved_at": datetime.now(timezone.utc),
        "expires_at": None,
        "status": ReservationStatus.WAITING
    }

    reservations[reservation["id"]] = reservation
    return reservation


async def get_reservation(reservation_id: int):
    return reservations.get(reservation_id)


async def get_reservations(page: int = 1, limit: int = 20):
    results = sorted(
        reservations.values(),
        key=lambda item: item["reserved_at"],
        reverse=True
    )

    start = (page - 1) * limit
    return results[start:start + limit]


def count_reservations():
    return len(reservations)


async def cancel_reservation(reservation_id: int):
    reservation = await get_reservation(reservation_id)

    if reservation is None:
        return None

    if reservation["status"] in (
        ReservationStatus.CANCELLED,
        ReservationStatus.FULFILLED
    ):
        return {"error": "Reservation cannot be cancelled"}

    book_id = reservation["book_id"]
    was_ready = reservation["status"] == ReservationStatus.READY

    reservation["status"] = ReservationStatus.CANCELLED
    reservation["expires_at"] = None

    if was_ready:
        await increase_available_copies(book_id, 1)
        await allocate_next_reservation(book_id)

    return reservation


async def allocate_next_reservation(book_id: int):
    waiting = [
        reservation
        for reservation in reservations.values()
        if (
            reservation["book_id"] == book_id
            and reservation["status"] == ReservationStatus.WAITING
        )
    ]

    if not waiting:
        return None

    reservation = min(
        waiting,
        key=lambda item: (item["reserved_at"], item["id"])
    )

    book = await get_book_by_id(book_id)

    if book is None or book["available_copies"] < 1:
        return None

    await decrease_available_copies(book_id, 1)

    reservation["status"] = ReservationStatus.READY
    reservation["expires_at"] = (
        datetime.now(timezone.utc)
        + timedelta(hours=RESERVATION_HOLD_HOURS)
    )

    return reservation



async def expire_ready_reservations(book_id: int | None = None):
    now = datetime.now(timezone.utc)
    expired_by_book = {}
    expired_count = 0

    for reservation in reservations.values():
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

        affected_book_id = reservation["book_id"]

        reservation["status"] = ReservationStatus.CANCELLED
        reservation["expires_at"] = None

        expired_by_book[affected_book_id] = (
            expired_by_book.get(affected_book_id, 0) + 1
        )
        expired_count += 1

    for affected_book_id, quantity in expired_by_book.items():
        await increase_available_copies(affected_book_id, quantity)

        for _ in range(quantity):
            allocated = await allocate_next_reservation(affected_book_id)
            if allocated is None:
                break

    return expired_count
