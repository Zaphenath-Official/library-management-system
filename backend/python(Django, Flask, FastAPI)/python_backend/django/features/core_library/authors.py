
"""
Core Library - Authors Service

Handles author-related business operations.
The database repository will be connected during integration.
"""

_repository = None


def set_repository(repository):
    """Connect the database repository to the authors service."""
    global _repository
    _repository = repository


def _get_repository():
    """Check whether the database repository is configured."""
    if _repository is None:
        raise RuntimeError(
            "Authors database repository has not been configured."
        )
    return _repository


def validate_author_data(data):
    """Validate author information before saving."""

    if not isinstance(data, dict):
        raise ValueError("Author data must be a dictionary.")

    if not data.get("name"):
        raise ValueError("Author name is required.")

    if not isinstance(data["name"], str):
        raise ValueError("Author name must be text.")

    if not data["name"].strip():
        raise ValueError("Author name cannot be empty.")

    return data


def list_authors(page=None, limit=None):
    """List authors with pagination."""
    repository = _get_repository()
    return repository.list_authors(page=page, limit=limit)


def create_author(data, requesting_user):
    """Create a new author."""
    validate_author_data(data)

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()
    return repository.create_author(data, requesting_user)


def get_author(author_id):
    """Retrieve a single author."""
    repository = _get_repository()
    author = repository.get_author(author_id)

    if author is None:
        raise LookupError("Author not found.")

    return author
