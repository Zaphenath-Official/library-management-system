from fastapi import APIRouter, Depends, HTTPException, Query

from features.api_gateway.dependencies import get_current_user
from features.api_gateway.schemas.books import BookInput
from features.external_integrations.isbn_service import (
    lookup_book_by_isbn,
)
from features.external_integrations.student_service import (
    verify_student_enrollment,
)


router = APIRouter(
    prefix="/external",
    tags=["External"],
)


@router.get(
    "/isbn/{isbn}",
    response_model=BookInput,
    operation_id="lookupBookByIsbn",
)
async def lookup_isbn(
    isbn: str,
    current_user: dict = Depends(get_current_user),
):
    book = await lookup_book_by_isbn(isbn)

    if book is None:
        raise HTTPException(
            status_code=404,
            detail="Book not found for this ISBN",
        )

    return book


@router.get(
    "/students/verify",
    operation_id="verifyStudentEnrollment",
)
async def verify_student(
    reg_no: str = Query(..., alias="regNo"),
):
    result = await verify_student_enrollment(reg_no)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Student registration number not found",
        )

    return result