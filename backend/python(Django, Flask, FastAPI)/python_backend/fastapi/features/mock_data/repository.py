
# Temporary in-memory storage.
# The database team will replace this with database-backed operations.

books: dict[int, dict] = {}
members: dict[int, dict] = {}
loans: dict[int, dict] = {}
payments: dict[int, dict] = {}
notifications: dict[int, dict] = {}

password_credentials: dict[int, str] = {}
member_roles: dict[int, str] = {}

_next_ids = {
    "book": 1,
    "member": 1,
    "loan": 1,
    "payment": 1,
}


def generate_id(record_type: str) -> int:
    """Generate the next ID for a record type."""
    if record_type not in _next_ids:
        raise ValueError(f"Unknown record type: {record_type}")

    record_id = _next_ids[record_type]
    _next_ids[record_type] += 1
    return record_id


def reset_repository() -> None:
    """Clear all mock records and reset ID counters."""
    books.clear()
    members.clear()
    loans.clear()
    payments.clear()
    password_credentials.clear()
    member_roles.clear()

    for record_type in _next_ids:
        _next_ids[record_type] = 1
