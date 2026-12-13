from fastapi import APIRouter, HTTPException, Query

from features.core_library.loans import get_loan_by_id

from .schemas import (
    FineStatus,
    FineResponse,
    FineList,
    FinePaymentInput,
    FineCalculationInput,
    FineCalculationResponse,
    PageMeta
)
from . import service


router = APIRouter(
    prefix="/fines",
    tags=["Fines"]
)


@router.get("/", response_model=FineList)
async def list_fines(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    fine_status: FineStatus | None = Query(None, alias="status"),
    member_id: int | None = Query(None, alias="memberId")
):
    results = await service.get_fines(
        page, limit, fine_status, member_id
    )

    total = service.count_fines(fine_status, member_id)

    return {
        "data": results,
        "meta": PageMeta(
            page=page,
            limit=limit,
            total=total
        )
    }


@router.get("/{fineId}", response_model=FineResponse)
async def get_fine(fineId: int):
    fine = await service.get_fine(fineId)

    if fine is None:
        raise HTTPException(
            status_code=404,
            detail="Fine not found"
        )

    return fine


@router.post(
    "/calculate",
    response_model=FineCalculationResponse
)
async def calculate_fine(
    calculation_data: FineCalculationInput
):
    loan = await get_loan_by_id(calculation_data.loanId)

    if loan is None:
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    calculation = service.calculate_overdue_fine(
        loan["due_date"]
    )

    return {
        "loanId": loan["id"],
        "daysOverdue": calculation["daysOverdue"],
        "amount": calculation["amount"]
    }


@router.post("/{fineId}/pay", response_model=FineResponse)
async def pay_fine(
    fineId: int,
    payment_data: FinePaymentInput | None = None
):
    receipt = payment_data.mpesaReceipt if payment_data else None

    result = await service.pay_fine(fineId, receipt)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Fine not found"
        )

    if result is False:
        raise HTTPException(
            status_code=409,
            detail="Fine has already been paid"
        )

    return result
