
"""
Core Library - Books Service

Handles book-related business operations.
The database repository will be connected during integration.
"""

_repository = None


def set_repository(repository):
    """Connect the database repository to the books service."""
    global _repository
    _repository = repository


def _get_repository():
    """Ensure the database connection has been configured."""
    if _repository is None:
        raise RuntimeError(
            "Books database repository has not been configured."
        )
    return _repository


def validate_book_data(data, partial=False):
    """Validate book information before saving."""

    if not isinstance(data, dict):
        raise ValueError("Book data must be a dictionary.")

    if not partial and not data.get("title"):
        raise ValueError("Book title is required.")

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            raise ValueError("Book title must be valid text.")
        if len(data["title"]) > 255:
            raise ValueError("Book title cannot exceed 255 characters.")

    if "isbn" in data:
        isbn = data["isbn"]
        if isbn is not None and (
            not isinstance(isbn, str) or len(isbn) > 20
        ):
            raise ValueError("ISBN must be text of at most 20 characters.")

    if "publisher" in data:
        publisher = data["publisher"]
        if publisher is not None and (
            not isinstance(publisher, str) or len(publisher) > 150
        ):
            raise ValueError("Publisher cannot exceed 150 characters.")

    if "publishedYear" in data:
        year = data["publishedYear"]
        if year is not None and (
            not isinstance(year, int) or isinstance(year, bool)
        ):
            raise ValueError("Published year must be a whole number.")

    if "totalCopies" in data:
        copies = data["totalCopies"]
        if not isinstance(copies, int) or isinstance(copies, bool) or copies < 0:
            raise ValueError("Total copies must be a non-negative whole number.")

    if "authorIds" in data:
        if not isinstance(data["authorIds"], list):
            raise ValueError("Author IDs must be provided as a list.")

    return data


def list_books(q=None, category_id=None, page=None, limit=None, sort=None):
    """List or search books with filtering and pagination."""
    repository = _get_repository()
    return repository.list_books(
        q=q,
        category_id=category_id,
        page=page,
        limit=limit,
        sort=sort
    )


def create_book(data):
    """Create a new book."""
    validate_book_data(data)
    repository = _get_repository()
    return repository.create_book(data)


def get_book(book_id):
    """Retrieve a single book."""
    repository = _get_repository()
    book = repository.get_book(book_id)

    if book is None:
        raise LookupError("Book not found.")

    return book


def replace_book(book_id, data):
    """Completely replace an existing book."""
    validate_book_data(data)
    repository = _get_repository()

    if repository.get_book(book_id) is None:
        raise LookupError("Book not found.")

    return repository.replace_book(book_id, data)


def update_book(book_id, data):
    """Partially update an existing book."""
    validate_book_data(data, partial=True)
    repository = _get_repository()

    if repository.get_book(book_id) is None:
        raise LookupError("Book not found.")

    return repository.update_book(book_id, data)


def delete_book(book_id):
    """Delete a book."""
    repository = _get_repository()

    if repository.get_book(book_id) is None:
        raise LookupError("Book not found.")

    return repository.delete_book(book_id)


def get_book_availability(book_id):
    """Provide book availability information to other features."""
    book = get_book(book_id)

    if isinstance(book, dict):
        return {
            "book_id": book_id,
            "available_copies": book.get("availableCopies", 0)
        }

    return {
        "book_id": book_id,
        "available_copies": getattr(book, "available_copies", 0)
    }
