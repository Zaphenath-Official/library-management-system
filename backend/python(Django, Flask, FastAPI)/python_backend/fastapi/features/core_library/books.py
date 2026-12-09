from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from ..database.models import Book


async def get_books(
    q: str | None,
    category_id: int | None,
    page: int,
    limit: int,
    sort: str,
    db: AsyncSession
):
    query = select(Book)

    if q:
        search = f"%{q}%"
        query = query.where(
            or_(
                Book.title.ilike(search),
                Book.isbn.ilike(search),
                Book.description.ilike(search)
            )
        )

    if category_id is not None:
        query = query.where(Book.category_id == category_id)

    total = await db.scalar(
        select(func.count()).select_from(query.subquery())
    )

    sort_fields = {
        "title": Book.title,
        "publishedYear": Book.published_year,
        "published_year": Book.published_year
    }

    descending = sort.startswith("-")
    sort_column = sort_fields.get(sort.lstrip("-"), Book.title)

    query = query.order_by(
        sort_column.desc() if descending else sort_column.asc()
    )

    query = query.offset((page - 1) * limit).limit(limit)

    result = await db.execute(query)

    return {
        "data": result.scalars().all(),
        "meta": {
            "page": page,
            "limit": limit,
            "total": total or 0
        }
    }

async def create_book(book_data: dict, db: AsyncSession):
    book_data = {
        key: value
        for key, value in book_data.items()
        if key != "author_ids"
    }

    book = Book(
        **book_data,
        available_copies=book_data.get("total_copies", 1)
    )

    db.add(book)
    await db.commit()
    await db.refresh(book)
    return book


async def get_book(book_id: int, db: AsyncSession):
    return await db.get(Book, book_id)


async def get_book_by_id(book_id: int, db: AsyncSession):
    return await db.get(Book, book_id)


async def update_book(book_id: int, book_data: dict, db: AsyncSession):
    book = await db.get(Book, book_id)

    if book is None:
        return None

    async def create_book(book_data: dict, db: AsyncSession):
        book_data = {
            key: value
            for key, value in book_data.items()
            if key != "author_ids"
        }

        book = Book(
            **book_data,
            available_copies=book_data.get("total_copies", 1)
        )

        db.add(book)
        await db.commit()
        await db.refresh(book)
        return book

    borrowed_copies = book.total_copies - book.available_copies

    if book_data["total_copies"] < borrowed_copies:
        raise ValueError("Total copies cannot be less than copies currently borrowed")

    for field, value in book_data.items():
        setattr(book, field, value)

    book.available_copies = book.total_copies - borrowed_copies

    await db.commit()
    await db.refresh(book)
    return book


async def patch_book(book_id: int, book_data: dict, db: AsyncSession):
    book = await db.get(Book, book_id)

    if book is None:
        return None

    updates = {
        key: value
        for key, value in book_data.items()
        if key != "author_ids"
           and (value is not None or key == "description")
    }

    if "total_copies" in updates:
        borrowed_copies = book.total_copies - book.available_copies

        if updates["total_copies"] < borrowed_copies:
            raise ValueError("Total copies cannot be less than copies currently borrowed")

        book.available_copies = updates["total_copies"] - borrowed_copies

    for field, value in updates.items():
        setattr(book, field, value)

    await db.commit()
    await db.refresh(book)
    return book


async def delete_book(book_id: int, db: AsyncSession):
    book = await db.get(Book, book_id)

    if book is None:
        return False

    await db.delete(book)
    await db.commit()
    return True


async def decrease_available_copies(
    book_id: int,
    quantity: int,
    db: AsyncSession
):
    book = await db.get(Book, book_id)

    if book is None or book.available_copies < quantity:
        return False

    book.available_copies -= quantity
    await db.commit()
    return True


async def increase_available_copies(
    book_id: int,
    quantity: int,
    db: AsyncSession
):
    book = await db.get(Book, book_id)

    if book is None:
        return False

    book.available_copies = min(
        book.available_copies + quantity,
        book.total_copies
    )

    await db.commit()
    return True