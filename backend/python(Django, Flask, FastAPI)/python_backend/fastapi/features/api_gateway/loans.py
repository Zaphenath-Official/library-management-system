
from typing import Literal

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException,Query
from sqlalchemy.ext.asyncio import AsyncSession

from features.database.connection import get_db
from features.core_library import (
    get_loans,
    get_loan,
    create_loan,
    return_loan,
    renew_loan,
)

from features.api_gateway.schemas.loans import (
    LoanInput,
    LoanResponse,
    LoanList,
)


router = APIRouter(prefix="/loans", tags=["Loans"])


def handle_loan_error(result):
    if isinstance(result, dict) and "error" in result:
        message = result["error"]

        if message in ["Loan not found", "Book not found",
                       "Member not found", "Associated book not found"]:
            code = 404
        elif message in ["No available copies of this book",
                         "Member is inactive",
                         "Loan has already been returned",
                         "Only active loans can be renewed",
                         "Overdue loans cannot be renewed",
                         "Maximum renewal limit reached"]:
            code = 409
        else:
            code = 400

        raise HTTPException(status_code=code, detail=message)

    return result


@router.get(
    "",
    response_model=LoanList,
    operation_id="listLoans"
)
async def list_loans(
member_id: int | None = Query(default=None, alias="memberId"),
    status: Literal["active", "returned", "overdue"] | None = None,
page: int = Query(default=1, ge=1),
limit: int = Query(default=20, ge=1),
    db: AsyncSession = Depends(get_db)
):
    if page < 1 or limit < 1:
        raise HTTPException(
            status_code=400,
            detail="Page and limit must be positive"
        )

    return await get_loans(member_id, status, page, limit, db)


@router.post(
    "",
    response_model=LoanResponse,
    status_code=201,
    operation_id="borrowBook"
)
async def borrow_book(
    loan_data: LoanInput,
    db: AsyncSession = Depends(get_db)
):
    result = await create_loan(
        loan_data.model_dump(by_alias=False),
        db
    )

    return handle_loan_error(result)


@router.get(
    "/{loanId}",
    response_model=LoanResponse,
    operation_id="getLoan"
)
async def retrieve_loan(
    loanId: int,
    db: AsyncSession = Depends(get_db)
):
    loan = await get_loan(loanId, db)

    if loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")

    return loan


@router.post(
    "/{loanId}/return",
    response_model=LoanResponse,
    operation_id="returnLoan"
)
async def return_book(
    loanId: int,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    result = await return_loan(loanId, background_tasks, db)
    return handle_loan_error(result)


@router.post(
    "/{loanId}/renew",
    response_model=LoanResponse,
    operation_id="renewLoan"
)
async def renew_book(
    loanId: int,
    db: AsyncSession = Depends(get_db)
):
    result = await renew_loan(loanId, db)
    return handle_loan_error(result)
