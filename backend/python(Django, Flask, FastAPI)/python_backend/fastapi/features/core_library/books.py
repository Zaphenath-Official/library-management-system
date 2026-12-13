
from features.mock_data.repository import books, loans, generate_id


def _check_duplicate_isbn(isbn: str | None, exclude_id: int | None = None):
    if isbn is None:
        return

    for book in books.values():
        if book["isbn"] == isbn and book["id"] != exclude_id:
            raise ValueError("ISBN already exists")


async def get_books(
    q: str | None,
    category_id: int | None,
    page: int,
    limit: int,
    sort: str,
):
    results = list(books.values())

    if q:
        search = q.lower()
        results = [
            book for book in results
            if search in (book["title"] or "").lower()
            or search in (book["isbn"] or "").lower()
            or search in (book["description"] or "").lower()
        ]

    if category_id is not None:
        results = [
            book for book in results
            if book["category_id"] == category_id
        ]

    sort_fields = {
        "title": "title",
        "publishedYear": "published_year",
        "published_year": "published_year",
    }

    descending = sort.startswith("-")
    sort_field = sort_fields.get(sort.lstrip("-"), "title")

    results.sort(
        key=lambda book: (
            book[sort_field] is None,
            book[sort_field] or ""
        ),
        reverse=descending,
    )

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


async def create_book(book_data: dict):
    _check_duplicate_isbn(book_data.get("isbn"))

    total_copies = book_data.get("total_copies", 1)

    book = {
        "id": generate_id("book"),
        "isbn": book_data.get("isbn"),
        "title": book_data["title"],
        "description": book_data.get("description"),
        "publisher": book_data.get("publisher"),
        "published_year": book_data.get("published_year"),
        "category_id": book_data.get("category_id"),
        "author_ids": book_data.get("author_ids", []),
        "total_copies": total_copies,
        "available_copies": total_copies,
    }

    books[book["id"]] = book
    return book


async def get_book(book_id: int):
    return books.get(book_id)


async def get_book_by_id(book_id: int):
    return books.get(book_id)


async def update_book(book_id: int, book_data: dict):
    book = books.get(book_id)

    if book is None:
        return None

    _check_duplicate_isbn(book_data.get("isbn"), exclude_id=book_id)

    borrowed_copies = book["total_copies"] - book["available_copies"]
    new_total = book_data["total_copies"]

    if new_total < borrowed_copies:
        raise ValueError(
            "Total copies cannot be less than copies currently borrowed"
        )

    book.update({
        "isbn": book_data.get("isbn"),
        "title": book_data["title"],
        "description": book_data.get("description"),
        "publisher": book_data.get("publisher"),
        "published_year": book_data.get("published_year"),
        "category_id": book_data.get("category_id"),
        "total_copies": new_total,
        "available_copies": new_total - borrowed_copies,
    })

    return book


async def patch_book(book_id: int, book_data: dict):
    book = books.get(book_id)

    if book is None:
        return None

    updates = {
        key: value
        for key, value in book_data.items()
        if value is not None or key == "description"
    }

    if "isbn" in updates:
        _check_duplicate_isbn(updates["isbn"], exclude_id=book_id)

    if "total_copies" in updates:
        borrowed_copies = book["total_copies"] - book["available_copies"]

        if updates["total_copies"] < borrowed_copies:
            raise ValueError(
                "Total copies cannot be less than copies currently borrowed"
            )

        book["available_copies"] = (
            updates["total_copies"] - borrowed_copies
        )

    book.update(updates)
    return book


async def delete_book(book_id: int):
    if book_id not in books:
        return False

    if any(loan["book_id"] == book_id for loan in loans.values()):
        raise ValueError(
            "Book is linked to existing library records"
        )

    del books[book_id]
    return True


async def decrease_available_copies(book_id: int, quantity: int):
    book = books.get(book_id)

    if book is None or book["available_copies"] < quantity:
        return False

    book["available_copies"] -= quantity
    return True


async def increase_available_copies(book_id: int, quantity: int):
    book = books.get(book_id)

    if book is None:
        return False

    book["available_copies"] = min(
        book["available_copies"] + quantity,
        book["total_copies"],
    )

    return True
