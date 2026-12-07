
"""
Core Library - Categories Service

Handles category-related business operations.
The database repository will be connected during integration.
"""

_repository = None


def set_repository(repository):
    """Connect the database repository to the categories service."""
    global _repository
    _repository = repository


def _get_repository():
    """Check whether the database repository is configured."""
    if _repository is None:
        raise RuntimeError(
            "Categories database repository has not been configured."
        )
    return _repository


def validate_category_data(data):
    """Validate category information before saving."""

    if not isinstance(data, dict):
        raise ValueError("Category data must be a dictionary.")

    if not data.get("name"):
        raise ValueError("Category name is required.")

    if not isinstance(data["name"], str):
        raise ValueError("Category name must be text.")

    if not data["name"].strip():
        raise ValueError("Category name cannot be empty.")

    return data


def list_categories():
    """List all book categories."""
    repository = _get_repository()
    return repository.list_categories()


def create_category(data, requesting_user):
    """Create a new book category."""
    validate_category_data(data)

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()
    return repository.create_category(data, requesting_user)


def get_category(category_id):
    """Retrieve a single category."""
    repository = _get_repository()
    category = repository.get_category(category_id)

    if category is None:
        raise LookupError("Category not found.")

    return category
