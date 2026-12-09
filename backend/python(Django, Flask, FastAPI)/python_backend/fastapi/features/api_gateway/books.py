from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..database.connection import get_db
from ..core_library import (
    get_books,
    create_book,
    get_book,
    update_book,
    patch_book,
    delete_book,
)
from .schemas.books import (
    BookInput,
    BookPatch,
    BookResponse,
    BookList,
)

router = APIRouter(prefix="/books", tags=["Books"])


@router.get("", response_model=BookList)
async def list_books(
    q: str | None = None,
    category_id: int | None = Query(default=None, alias="categoryId"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    sort: str = "title",
    db: AsyncSession = Depends(get_db),
):
    return await get_books(q, category_id, page, limit, sort, db)


@router.post(
    "",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_book(
    book_data: BookInput,
    db: AsyncSession = Depends(get_db),
):
    try:
        return await create_book(
            book_data.model_dump(
                by_alias=False,
                exclude={"author_ids"},
            ),
            db,
        )
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="ISBN already exists")


@router.get("/{bookId}", response_model=BookResponse)
async def read_book(
    bookId: int,
    db: AsyncSession = Depends(get_db),
):
    book = await get_book(bookId, db)

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@router.put("/{bookId}", response_model=BookResponse)
async def replace_book(
    bookId: int,
    book_data: BookInput,
    db: AsyncSession = Depends(get_db),
):
    try:
        book = await update_book(
            bookId,
            book_data.model_dump(
                by_alias=False,
                exclude={"author_ids"},
            ),
            db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="ISBN already exists")

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@router.patch("/{bookId}", response_model=BookResponse)
async def update_book_details(
    bookId: int,
    book_data: BookPatch,
    db: AsyncSession = Depends(get_db),
):
    try:
        book = await patch_book(
            bookId,
            book_data.model_dump(
                by_alias=False,
                exclude_unset=True,
            ),
            db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="ISBN already exists")

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@router.delete("/{bookId}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_book(
    bookId: int,
    db: AsyncSession = Depends(get_db),
):
    try:
        deleted = await delete_book(bookId, db)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Book is linked to existing library records",
        )

    if not deleted:
        raise HTTPException(status_code=404, detail="Book not found")

    return Response(status_code=status.HTTP_204_NO_CONTENT)