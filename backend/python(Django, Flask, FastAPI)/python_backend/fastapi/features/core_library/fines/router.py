
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from features.database.connection import get_db
from .models import Fine, FineStatus
from .schemas import (
    FineResponse,
    FineList,
    FinePaymentInput,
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
    limit: int = Query(10, ge=1),
    fine_status: FineStatus | None = Query(None, alias="status"),
    member_id: int | None = Query(None, alias="memberId"),
    db: AsyncSession = Depends(get_db)
):
    fines = await service.get_fines(
        db, page, limit, fine_status, member_id
    )

    count_query = select(func.count()).select_from(Fine)

    if fine_status is not None:
        count_query = count_query.where(Fine.status == fine_status)

    if member_id is not None:
        count_query = count_query.where(Fine.member_id == member_id)

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    return {
        "data": fines,
        "meta": PageMeta(
            page=page,
            limit=limit,
            total=total
        )
    }


@router.get("/{fineId}", response_model=FineResponse)
async def get_fine(
    fineId: int,
    db: AsyncSession = Depends(get_db)
):
    fine = await service.get_fine(db, fineId)

    if fine is None:
        raise HTTPException(
            status_code=404,
            detail="Fine not found"
        )

    return fine


@router.post("/calculate")
async def calculate_fine():
    raise HTTPException(
        status_code=501,
        detail="Fine calculation will be connected to the Loans module"
    )


@router.post("/{fineId}/pay", response_model=FineResponse)
async def pay_fine(
    fineId: int,
    payment_data: FinePaymentInput | None = None,
    db: AsyncSession = Depends(get_db)
):
    receipt = payment_data.mpesaReceipt if payment_data else None

    result = await service.pay_fine(
        db, fineId, receipt
    )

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
