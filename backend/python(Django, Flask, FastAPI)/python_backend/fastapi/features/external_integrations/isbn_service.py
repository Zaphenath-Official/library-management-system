MOCK_ISBN_BOOKS = {
    "9780000000001": {
        "isbn": "9780000000001",
        "title": "Things Fall Apart",
        "description": "A novel by Chinua Achebe.",
        "publisher": "Heinemann",
        "publishedYear": 1958,
        "categoryId": 1,
        "authorIds": [1],
        "totalCopies": 1,
    }
}


async def lookup_book_by_isbn(isbn: str):
    return MOCK_ISBN_BOOKS.get(isbn)