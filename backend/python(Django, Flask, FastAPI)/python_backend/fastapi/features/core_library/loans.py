
from datetime import date, datetime, timedelta

from features.mock_data.repository import (
    loans,
    generate_id,
)
from .books import get_book_by_id
from .members import get_member_by_id, check_member_active


LOAN_PERIOD_DAYS = 14
MAX_RENEWALS = 1
RENEWAL_EXTENSION_DAYS = 7


async def get_loans(
    member_id: int | None,
    status: str | None,
    page: int,
    limit: int,
):
    results = list(loans.values())

    if member_id is not None:
        results = [
            loan for loan in results
            if loan["member_id"] == member_id
        ]

    if status is not None:
        results = [
            loan for loan in results
            if loan["status"] == status
        ]

    results.sort(key=lambda loan: loan["id"], reverse=True)

    total = len(results)
    start = (page - 1) * limit

    return {
        "data": results[start:start + limit],
        "meta": {
            "page": page,
            "limit": limit,
            "total": total,
        },
    }


async def get_loan(loan_id: int):
    return loans.get(loan_id)


async def get_loan_by_id(loan_id: int):
    return loans.get(loan_id)


async def create_loan(loan_data: dict):
    book_id = loan_data["book_id"]
    member_id = loan_data["member_id"]

    book = await get_book_by_id(book_id)

    if book is None:
        return {"error": "Book not found"}

    member = await get_member_by_id(member_id)

    if member is None:
        return {"error": "Member not found"}

    if not await check_member_active(member_id):
        return {"error": "Member is inactive"}

    if book["available_copies"] < 1:
        return {"error": "No available copies of this book"}

    loan = {
        "id": generate_id("loan"),
        "book_id": book_id,
        "member_id": member_id,
        "borrowed_at": datetime.utcnow(),
        "due_date": date.today() + timedelta(days=LOAN_PERIOD_DAYS),
        "returned_at": None,
        "renewal_count": 0,
        "status": "active",
    }

    book["available_copies"] -= 1
    loans[loan["id"]] = loan

    return loan


async def return_loan(loan_id: int, background_tasks=None):
    loan = loans.get(loan_id)

    if loan is None:
        return {"error": "Loan not found"}

    if loan["status"] == "returned":
        return {"error": "Loan has already been returned"}

    book = await get_book_by_id(loan["book_id"])

    if book is None:
        return {"error": "Associated book not found"}

    loan["status"] = "returned"
    loan["returned_at"] = datetime.utcnow()

    book["available_copies"] = min(
        book["available_copies"] + 1,
        book["total_copies"],
    )

    return loan


async def renew_loan(loan_id: int):
    loan = loans.get(loan_id)

    if loan is None:
        return {"error": "Loan not found"}

    if loan["status"] != "active":
        return {"error": "Only active loans can be renewed"}

    if loan["due_date"] < date.today():
        return {"error": "Overdue loans cannot be renewed"}

    if loan["renewal_count"] >= MAX_RENEWALS:
        return {"error": "Maximum renewal limit reached"}

    loan["due_date"] += timedelta(days=RENEWAL_EXTENSION_DAYS)
    loan["renewal_count"] += 1

    return loan
