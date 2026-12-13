from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

from .schemas import FineStatus, FineReason
from config import OVERDUE_FINE_RATE, OVERDUE_FINE_GRACE_DAYS
from features.mock_data.repository import fines, generate_id


async def create_fine(
    loan_id: int,
    member_id: int,
    amount: Decimal,
    reason: FineReason
):
    # Prevent duplicate fines for the same loan and reason
    for fine in fines.values():
        if fine["loan_id"] == loan_id and fine["reason"] == reason:
            return fine

    fine = {
        "id": generate_id("fine"),
        "loan_id": loan_id,
        "member_id": member_id,
        "amount": Decimal(str(amount)),
        "reason": reason,
        "status": FineStatus.UNPAID,
        "issued_at": datetime.now(timezone.utc),
        "paid_at": None,
        "mpesa_receipt": None
    }

    fines[fine["id"]] = fine
    return fine


async def get_fine(fine_id: int):
    return fines.get(fine_id)


async def get_fines(
    page: int = 1,
    limit: int = 20,
    fine_status: FineStatus | None = None,
    member_id: int | None = None
):
    results = list(fines.values())

    if fine_status is not None:
        results = [
            fine for fine in results
            if fine["status"] == fine_status
        ]

    if member_id is not None:
        results = [
            fine for fine in results
            if fine["member_id"] == member_id
        ]

    results.sort(
        key=lambda fine: fine["issued_at"],
        reverse=True
    )

    start = (page - 1) * limit
    return results[start:start + limit]


def count_fines(
    fine_status: FineStatus | None = None,
    member_id: int | None = None
):
    results = list(fines.values())

    if fine_status is not None:
        results = [
            fine for fine in results
            if fine["status"] == fine_status
        ]

    if member_id is not None:
        results = [
            fine for fine in results
            if fine["member_id"] == member_id
        ]

    return len(results)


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
    fine_id: int,
    mpesa_receipt: str | None = None
):
    fine = await get_fine(fine_id)

    if fine is None:
        return None

    if fine["status"] == FineStatus.PAID:
        return False

    fine["status"] = FineStatus.PAID
    fine["paid_at"] = datetime.now(timezone.utc)
    fine["mpesa_receipt"] = mpesa_receipt

    return fine


async def has_unpaid_fines(member_id: int) -> bool:
    return any(
        fine["member_id"] == member_id
        and fine["status"] == FineStatus.UNPAID
        for fine in fines.values()
    )
