
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from features.database.connection import get_db
from .schemas import (
    ReservationInput,
    ReservationResponse,
    ReservationList,
    PageMeta
)
from . import service


router = APIRouter(
    prefix="/reservations",
    tags=["Reservations"]
)


@router.get("/", response_model=ReservationList)
async def list_reservations(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    reservations = await service.get_reservations(
        db, page, limit
    )

    total = service.count_reservations()

    return {
        "data": reservations,
        "meta": PageMeta(
            page=page,
            limit=limit,
            total=total
        )
    }


@router.post(
    "/",
    response_model=ReservationResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_reservation(
    reservation_data: ReservationInput,
    db: AsyncSession = Depends(get_db)
):
    result = await service.create_reservation(
        db,
        reservation_data.bookId,
        reservation_data.memberId
    )

    if isinstance(result, dict) and "error" in result:
        error = result["error"]

        if "doesn't exist" in error:
            raise HTTPException(status_code=404, detail=error)

        if error == "Member is inactive":
            raise HTTPException(status_code=403, detail=error)

        raise HTTPException(status_code=409, detail=error)

    return result


@router.get(
    "/{reservationId}",
    response_model=ReservationResponse
)
async def get_reservation(
    reservationId: int,
    db: AsyncSession = Depends(get_db)
):
    reservation = await service.get_reservation(
        db, reservationId
    )

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail="Reservation not found"
        )

    return reservation


@router.delete(
    "/{reservationId}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_reservation(
    reservationId: int,
    db: AsyncSession = Depends(get_db)
):
    reservation = await service.cancel_reservation(
        db, reservationId
    )

    if reservation is None:
        raise HTTPException(
            status_code=404,
            detail="Reservation not found"
        )

    if isinstance(reservation, dict) and "error" in reservation:
        raise HTTPException(
            status_code=409,
            detail=reservation["error"]
        )

    return None
