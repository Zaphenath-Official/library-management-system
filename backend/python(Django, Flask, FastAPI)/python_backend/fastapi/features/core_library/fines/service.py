
from datetime import date, datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Fine, FineStatus, FineReason


async def create_fine(
    db: AsyncSession,
    loan_id: int,
    member_id: int,
    amount: float,
    reason: FineReason
):
    fine = Fine(
        loan_id=loan_id,
        member_id=member_id,
        amount=amount,
        reason=reason,
        status=FineStatus.UNPAID
    )

    db.add(fine)
    await db.commit()
    await db.refresh(fine)

    return fine


async def get_fine(
    db: AsyncSession,
    fine_id: int
):
    result = await db.execute(
        select(Fine).where(Fine.id == fine_id)
    )

    return result.scalar_one_or_none()


async def get_fines(
    db: AsyncSession,
    page: int = 1,
    limit: int = 10,
    fine_status: FineStatus | None = None,
    member_id: int | None = None
):
    statement = select(Fine)

    if fine_status is not None:
        statement = statement.where(Fine.status == fine_status)

    if member_id is not None:
        statement = statement.where(Fine.member_id == member_id)

    statement = (
        statement
        .order_by(Fine.issued_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
    )

    result = await db.execute(statement)

    return result.scalars().all()


def calculate_overdue_fine(
    due_date: date,
    daily_rate: float
):
    today = date.today()

    days_overdue = max((today - due_date).days, 0)
    amount = days_overdue * daily_rate

    return {
        "daysOverdue": days_overdue,
        "amount": round(amount, 2)
    }


async def pay_fine(
    db: AsyncSession,
    fine_id: int,
    mpesa_receipt: str | None = None
):
    fine = await get_fine(db, fine_id)

    if fine is None:
        return None

    if fine.status == FineStatus.PAID:
        return False

    fine.status = FineStatus.PAID
    fine.paid_at = datetime.now(timezone.utc)
    fine.mpesa_receipt = mpesa_receipt

    await db.commit()
    await db.refresh(fine)

    return fine
async def has_unpaid_fines(
    db: AsyncSession,
    member_id: int
) -> bool:
    result = await db.execute(
        select(Fine.id).where(
            Fine.member_id == member_id,
            Fine.status == FineStatus.UNPAID
        ).limit(1)
    )

    return result.scalar_one_or_none() is not None