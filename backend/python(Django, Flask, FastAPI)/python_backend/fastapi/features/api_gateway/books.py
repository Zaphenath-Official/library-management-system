
from fastapi import APIRouter, HTTPException, Query, Response, status

from features.core_library import (
    get_books,
    create_book,
    get_book,
    update_book,
    patch_book,
    delete_book,
)

from features.api_gateway.schemas.books import (
    BookInput,
    BookPatch,
    BookResponse,
    BookList,
)
from fastapi import Depends
from features.api_gateway.dependencies import get_current_user

router = APIRouter(
    prefix="/books",
    tags=["Books"],
    dependencies=[Depends(get_current_user)],
)


@router.get("", response_model=BookList)
async def list_books(
    q: str | None = None,
    category_id: int | None = Query(default=None, alias="categoryId"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    sort: str = "title",
):
    return await get_books(q, category_id, page, limit, sort)


@router.post(
    "",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_book(book_data: BookInput):
    try:
        return await create_book(
            book_data.model_dump(
                by_alias=False,
                exclude={"author_ids"},
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.get("/{bookId}", response_model=BookResponse)
async def read_book(bookId: int):
    book = await get_book(bookId)

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@router.put("/{bookId}", response_model=BookResponse)
async def replace_book(bookId: int, book_data: BookInput):
    try:
        book = await update_book(
            bookId,
            book_data.model_dump(
                by_alias=False,
                exclude={"author_ids"},
            ),
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@router.patch("/{bookId}", response_model=BookResponse)
async def update_book_details(bookId: int, book_data: BookPatch):
    try:
        book = await patch_book(
            bookId,
            book_data.model_dump(
                by_alias=False,
                exclude_unset=True,
            ),
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@router.delete("/{bookId}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_book(bookId: int):
    try:
        deleted = await delete_book(bookId)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    if not deleted:
        raise HTTPException(status_code=404, detail="Book not found")

    return Response(status_code=status.HTTP_204_NO_CONTENT)
