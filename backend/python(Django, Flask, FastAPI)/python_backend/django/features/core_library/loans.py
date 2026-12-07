
"""
Core Library - Loans Service

Handles borrowing, returning, renewing and tracking loans.
The database repository and authentication will be connected
during team integration.
"""

_repository = None


def set_repository(repository):
    """Connect the database repository."""
    global _repository
    _repository = repository


def _get_repository():
    if _repository is None:
        raise RuntimeError(
            "Loans database repository has not been configured."
        )
    return _repository


def list_loans(
    member_id=None,
    status=None,
    page=None,
    limit=None,
    requesting_user=None
):
    """List loans with filters and pagination."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()

    return repository.list_loans(
        member_id=member_id,
        status=status,
        page=page,
        limit=limit,
        requesting_user=requesting_user
    )


def borrow_book(data, requesting_user):
    """Borrow an available book after checking eligibility."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    if not isinstance(data, dict):
        raise ValueError("Loan data must be a dictionary.")

    if not data.get("bookId"):
        raise ValueError("Book ID is required.")

    repository = _get_repository()

    return repository.borrow_book(
        data=data,
        requesting_user=requesting_user
    )


def get_loan(loan_id, requesting_user):
    """Retrieve a loan with ownership authorization."""

    if requesting_user is None:
        raise PermissionError("Authentication is required.")

    repository = _get_repository()
    loan = repository.get_loan(loan_id)

    if loan is None:
        raise LookupError("Loan not found.")

    repository.check_loan_access(loan, requesting_user)
    return loan


def return_loan(loan_id, requesting_user):
    """Return a borrowed book and close its loan."""

    loan = get_loan(loan_id, requesting_user)

    return _get_repository().return_loan(loan_id)


def renew_loan(loan_id, requesting_user):
    """Renew a loan after checking renewal eligibility."""

    loan = get_loan(loan_id, requesting_user)

    return _get_repository().renew_loan(loan_id)


def get_loan_details(loan_id):
    """Provide loan information to other features."""

    repository = _get_repository()
    loan = repository.get_loan(loan_id)

    if loan is None:
        raise LookupError("Loan not found.")

    return loan


def get_overdue_loans(as_of=None):
    """Provide overdue loan records to background jobs."""

    repository = _get_repository()
    return repository.get_overdue_loans(as_of=as_of)


def get_member_active_loans(member_id):
    """Provide a member's active loans to other features."""

    repository = _get_repository()
    return repository.get_member_active_loans(member_id)
