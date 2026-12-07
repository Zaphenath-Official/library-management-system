
"""
Core Library - Members Service

Handles library member operations.
The database repository and authentication checks
will be connected during integration.
"""

_repository = None


def set_repository(repository):
    """Connect the database repository."""
    global _repository
    _repository = repository


def _get_repository():
    if _repository is None:
        raise RuntimeError(
            "Members database repository has not been configured."
        )
    return _repository


def validate_member_data(data):
    """Validate member information."""

    if not isinstance(data, dict):
        raise ValueError("Member data must be a dictionary.")

    if not data.get("name"):
        raise ValueError("Member name is required.")

    if not isinstance(data["name"], str):
        raise ValueError("Member name must be text.")

    if not data["name"].strip():
        raise ValueError("Member name cannot be empty.")

    return data


def list_members(page=None, limit=None):
    """List members with pagination. Authorization is required."""
    repository = _get_repository()
    return repository.list_members(page=page, limit=limit)


def register_member(data):
    """Register a new library member."""
    if not isinstance(data, dict) or not data:
        raise ValueError("Update data must be a non-empty dictionary.")

def get_member(member_id, requesting_user):
    """Retrieve member details with ownership authorization."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()
    member = repository.get_member(member_id)

    if member is None:
        raise LookupError("Member not found.")

    repository.check_member_access(member, requesting_user)
    return member


def update_member(member_id, data, requesting_user):
    """Update member details with authorization."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    validate_member_data(data)
    repository = _get_repository()
    member = repository.get_member(member_id)

    if member is None:
        raise LookupError("Member not found.")

    repository.check_member_access(member, requesting_user)
    return repository.update_member(member_id, data)


def deactivate_member(member_id, requesting_user):
    """Deactivate a member. Librarian authorization is required."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()
    member = repository.get_member(member_id)

    if member is None:
        raise LookupError("Member not found.")

    repository.check_librarian_access(requesting_user)
    return repository.deactivate_member(member_id)


def get_member_details(member_id):
    """Provide member information to other features."""
    repository = _get_repository()
    member = repository.get_member(member_id)

    if member is None:
        raise LookupError("Member not found.")

    return member
