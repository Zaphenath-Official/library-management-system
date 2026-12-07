
"""
Core Library - Reservations Service

Handles book reservations and cancellations.
The database repository will be connected during integration.
"""

_repository = None


def set_repository(repository):
    """Connect the database repository."""
    global _repository
    _repository = repository


def _get_repository():
    if _repository is None:
        raise RuntimeError(
            "Reservations database repository has not been configured."
        )
    return _repository


def list_reservations(page=None, limit=None, requesting_user=None):
    """List reservations with pagination."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()

    return repository.list_reservations(
        page=page,
        limit=limit,
        requesting_user=requesting_user
    )


def create_reservation(data, requesting_user):
    """Create a book reservation."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    if not isinstance(data, dict):
        raise ValueError("Reservation data must be a dictionary.")

    if not data.get("bookId"):
        raise ValueError("Book ID is required.")

    repository = _get_repository()

    return repository.create_reservation(
        data=data,
        requesting_user=requesting_user
    )


def get_reservation(reservation_id, requesting_user):
    """Retrieve a reservation with authorization."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()
    reservation = repository.get_reservation(reservation_id)

    if reservation is None:
        raise LookupError("Reservation not found.")

    repository.check_reservation_access(
        reservation,
        requesting_user
    )

    return reservation


def cancel_reservation(reservation_id, requesting_user):
    """Cancel an existing reservation."""

    get_reservation(reservation_id, requesting_user)

    return _get_repository().cancel_reservation(reservation_id)
