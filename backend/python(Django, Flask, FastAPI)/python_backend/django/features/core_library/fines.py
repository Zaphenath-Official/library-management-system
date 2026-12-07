
"""
Core Library - Fines Service

Handles fine listing, calculation and payment verification.
Payment processing is delegated to the Payments team.
"""

_repository = None
_payment_service = None


def set_repository(repository):
    """Connect the database repository."""
    global _repository
    _repository = repository


def set_payment_service(payment_service):
    """Connect the Payments team service."""
    global _payment_service
    _payment_service = payment_service


def _get_repository():
    if _repository is None:
        raise RuntimeError(
            "Fines database repository has not been configured."
        )
    return _repository


def _get_payment_service():
    if _payment_service is None:
        raise RuntimeError(
            "Payment service has not been configured."
        )
    return _payment_service


def list_fines(status=None, page=None, limit=None, requesting_user=None):
    """List fines with filtering and pagination."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()

    return repository.list_fines(
        status=status,
        page=page,
        limit=limit,
        requesting_user=requesting_user
    )


def get_fine(fine_id, requesting_user):
    """Retrieve a fine with authorization."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()
    fine = repository.get_fine(fine_id)

    if fine is None:
        raise LookupError("Fine not found.")

    repository.check_fine_access(fine, requesting_user)
    return fine


def calculate_fine(loan_id, requesting_user):
    """Calculate the fine for a loan."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()

    return repository.calculate_fine(
        loan_id,
        requesting_user
    )


def pay_fine(fine_id, mpesa_receipt=None, requesting_user=None):
    """
    Request payment verification from the Payments team.
    A receipt alone does not prove that payment succeeded.
    """

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    if not mpesa_receipt:
        raise ValueError("M-Pesa receipt is required.")

    fine = get_fine(fine_id, requesting_user)

    payment_service = _get_payment_service()

    verified = payment_service.verify_fine_payment(
        fine_id,
        mpesa_receipt
    )

    if not verified:
        raise ValueError("Fine payment could not be verified.")

    return _get_repository().get_fine(fine_id)


def get_member_unpaid_fines(member_id):
    """Provide a member's unpaid fines to other features."""

    repository = _get_repository()

    return repository.get_member_unpaid_fines(member_id)
