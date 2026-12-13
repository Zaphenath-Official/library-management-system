
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

from .models import FineStatus, FineReason
from config import OVERDUE_FINE_RATE, OVERDUE_FINE_GRACE_DAYS


# Temporary in-memory mock storage
MOCK_FINES = []
NEXT_FINE_ID = 1


async def create_fine(
    db,
    loan_id: int,
    member_id: int,
    amount: Decimal,
    reason: FineReason
):
    global NEXT_FINE_ID

    # Prevent duplicate fines for the same loan and reason
    for fine in MOCK_FINES:
        if fine["loan_id"] == loan_id and fine["reason"] == reason:
            return fine

    fine = {
        "id": NEXT_FINE_ID,
        "loan_id": loan_id,
        "member_id": member_id,
        "amount": Decimal(str(amount)),
        "reason": reason,
        "status": FineStatus.UNPAID,
        "issued_at": datetime.now(timezone.utc),
        "paid_at": None,
        "mpesa_receipt": None
    }

    MOCK_FINES.append(fine)
    NEXT_FINE_ID += 1

    return fine


async def get_fine(db, fine_id: int):
    for fine in MOCK_FINES:
        if fine["id"] == fine_id:
            return fine

    return None


async def get_fines(
    db,
    page: int = 1,
    limit: int = 20,
    fine_status: FineStatus | None = None,
    member_id: int | None = None
):
    fines = MOCK_FINES.copy()

    if fine_status is not None:
        fines = [
            fine for fine in fines
            if fine["status"] == fine_status
        ]

    if member_id is not None:
        fines = [
            fine for fine in fines
            if fine["member_id"] == member_id
        ]

    fines.sort(
        key=lambda fine: fine["issued_at"],
        reverse=True
    )

    start = (page - 1) * limit
    return fines[start:start + limit]


def count_fines(
    fine_status: FineStatus | None = None,
    member_id: int | None = None
):
    fines = MOCK_FINES

    if fine_status is not None:
        fines = [
            fine for fine in fines
            if fine["status"] == fine_status
        ]

    if member_id is not None:
        fines = [
            fine for fine in fines
            if fine["member_id"] == member_id
        ]

    return len(fines)


def calculate_overdue_fine(
    due_date: date,
    daily_rate: Decimal | None = None
):
    today = date.today()

    rate = (
        daily_rate
        if daily_rate is not None
        else Decimal(str(OVERDUE_FINE_RATE))
    )

    days_overdue = max(
        (today - due_date).days - OVERDUE_FINE_GRACE_DAYS,
        0
    )

    amount = (Decimal(days_overdue) * rate).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    return {
        "daysOverdue": days_overdue,
        "amount": amount
    }


async def pay_fine(
    db,
    fine_id: int,
    mpesa_receipt: str | None = None
):
    fine = await get_fine(db, fine_id)

    if fine is None:
        return None

    if fine["status"] == FineStatus.PAID:
        return False

    fine["status"] = FineStatus.PAID
    fine["paid_at"] = datetime.now(timezone.utc)
    fine["mpesa_receipt"] = mpesa_receipt

    return fine


async def has_unpaid_fines(
    db,
    member_id: int
) -> bool:
    return any(
        fine["member_id"] == member_id
        and fine["status"] == FineStatus.UNPAID
        for fine in MOCK_FINES
    )
