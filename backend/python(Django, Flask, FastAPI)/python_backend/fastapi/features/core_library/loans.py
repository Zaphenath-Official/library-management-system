
from datetime import date, datetime, timedelta

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..database.models import Loan
from .books import get_book_by_id
from .members import get_member_by_id, check_member_active
from .fines.service import has_unpaid_fines
from .fines.service import calculate_overdue_fine, create_fine
from .fines.models import FineReason
from .reservations.service import (
    allocate_next_reservation,
    expire_ready_reservations
)
from .reservations.models import Reservation, ReservationStatus

LOAN_PERIOD_DAYS = 14
MAX_RENEWALS = 1
RENEWAL_EXTENSION_DAYS = 7


async def get_loans(
    member_id: int | None,
    status: str | None,
    page: int,
    limit: int,
    db: AsyncSession
):
    query = select(Loan)

    if member_id is not None:
        query = query.where(Loan.member_id == member_id)

    if status is not None:
        query = query.where(Loan.status == status)

    total = await db.scalar(
        select(func.count()).select_from(query.subquery())
    )

    query = query.order_by(Loan.id.desc())
    query = query.offset((page - 1) * limit).limit(limit)

    result = await db.execute(query)

    return {
        "data": result.scalars().all(),
        "meta": {
            "page": page,
            "limit": limit,
            "total": total or 0
        }
    }


async def get_loan(loan_id: int, db: AsyncSession):
    return await db.get(Loan, loan_id)


async def get_loan_by_id(loan_id: int, db: AsyncSession):
    return await db.get(Loan, loan_id)



async def create_loan(loan_data: dict, db: AsyncSession):
    book_id = loan_data["book_id"]
    member_id = loan_data["member_id"]

    book = await get_book_by_id(book_id, db)

    if book is None:
        return {"error": "Book not found"}

    member = await get_member_by_id(member_id, db)

    if member is None:
        return {"error": "Member not found"}

    if not await check_member_active(member_id, db):
        return {"error": "Member is inactive"}

    if await has_unpaid_fines(db, member_id):
        return {"error": "Member has unpaid fines"}
    await expire_ready_reservations(db, book_id)

    # Check whether this member has a ready reservation
    result = await db.execute(
        select(Reservation).where(
            Reservation.book_id == book_id,
            Reservation.member_id == member_id,
            Reservation.status == ReservationStatus.READY
        )
    )
    reservation = result.scalar_one_or_none()

    # A ready reservation already holds a copy
    has_reserved_copy = reservation is not None

    if not has_reserved_copy and book.available_copies < 1:
        return {"error": "No available copies of this book"}

    try:
        loan = Loan(
            book_id=book_id,
            member_id=member_id,
            borrowed_at=datetime.utcnow(),
            due_date=date.today() + timedelta(days=LOAN_PERIOD_DAYS),
            status="active"
        )

        db.add(loan)

        if has_reserved_copy:
            # The copy was already held during reservation allocation
            reservation.status = ReservationStatus.FULFILLED
            reservation.expires_at = None
        else:
            # Ordinary borrowing uses an available copy
            book.available_copies -= 1

        await db.commit()
        await db.refresh(loan)
        return loan

    except Exception:
        await db.rollback()
        raise



async def return_loan(
    loan_id: int,
    background_tasks,
    db: AsyncSession
):
    loan = await db.get(Loan, loan_id)

    if loan is None:
        return {"error": "Loan not found"}

    if loan.status == "returned":
        return {"error": "Loan has already been returned"}

    book = await get_book_by_id(loan.book_id, db)

    if book is None:
        return {"error": "Associated book not found"}

    try:
        # Calculate overdue fine before completing the return
        calculation = calculate_overdue_fine(loan.due_date)

        # Issue a fine only when the amount is greater than zero
        if calculation["amount"] > 0:
            await create_fine(
                db=db,
                loan_id=loan.id,
                member_id=loan.member_id,
                amount=calculation["amount"],
                reason=FineReason.OVERDUE
            )

        # Complete the loan return
        loan.status = "returned"
        loan.returned_at = datetime.utcnow()

        # Return the book to inventory
        book.available_copies = min(
            book.available_copies + 1,
            book.total_copies
        )
        await allocate_next_reservation(db, book.id)

        # Save the loan return and fine together
        await db.commit()
        await db.refresh(loan)

        return loan

    except Exception:
        await db.rollback()
        raise

async def renew_loan(
    loan_id: int,
    db: AsyncSession
):
    loan = await db.get(Loan, loan_id)

    if loan is None:
        return {"error": "Loan not found"}

    if loan.status != "active":
        return {"error": "Only active loans can be renewed"}

    if loan.due_date < date.today():
        return {"error": "Overdue loans cannot be renewed"}

    if loan.renewal_count >= MAX_RENEWALS:
        return {"error": "Maximum renewal limit reached"}

    try:
        loan.due_date = loan.due_date + timedelta(
            days=RENEWAL_EXTENSION_DAYS
        )
        loan.renewal_count += 1

        await db.commit()
        await db.refresh(loan)

        return loan

    except Exception:
        await db.rollback()
        raise

