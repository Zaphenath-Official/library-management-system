"""
CORE LIBRARY FEATURE INTERFACE

EXPOSES:
Functions provided by the Core Library feature.

REQUIRES:
Functions needed from other features.

All database operations receive an AsyncSession as db.
"""

# BOOKS
BOOKS_EXPOSES = {
    "get_books": ["q", "category_id", "page", "limit", "sort", "db"],
    "create_book": ["book_data", "db"],
    "get_book": ["book_id", "db"],
    "update_book": ["book_id", "book_data", "db"],
    "patch_book": ["book_id", "book_data", "db"],
    "delete_book": ["book_id", "db"],
    "get_book_by_id": ["book_id", "db"],
    "decrease_available_copies": ["book_id", "quantity", "db"],
    "increase_available_copies": ["book_id", "quantity", "db"],
}

BOOKS_REQUIRES = {}

# MEMBERS
MEMBERS_EXPOSES = {
    "get_members": ["page", "limit", "db"],
    "get_member": ["member_id", "db"],
    "register_member": ["member_data", "db"],
    "update_member": ["member_id", "member_data", "db"],
    "deactivate_member": ["member_id", "db"],
    "get_member_by_id": ["member_id", "db"],
    "check_member_active": ["member_id", "db"],
}

MEMBERS_REQUIRES = {}

# LOANS

LOANS_EXPOSES = {
    "get_loans": ["member_id", "status", "page", "limit", "db"],
    "create_loan": ["loan_data", "db"],
    "get_loan": ["loan_id", "db"],
    "return_loan": ["loan_id", "background_tasks", "db"],
    "renew_loan": ["loan_id", "db"],
    "get_loan_by_id": ["loan_id", "db"],
}

LOANS_REQUIRES = {
    "Books": [
        "get_book_by_id(book_id, db)",
    ],
    "Members": [
        "get_member_by_id(member_id, db)",
        "check_member_active(member_id, db)",
    ],
    "Fines": [
        "check_unpaid_fines(member_id, db)",
        "get_fine_by_loan_id(loan_id, db)",
        "create_overdue_fine(loan_id, member_id, amount, db)",
    ],
    "Reservations": [
        "check_book_reserved_by_another_member(book_id, member_id, db)",
    ],
}
# RESERVATIONS
RESERVATIONS_EXPOSES = {
    "get_reservations": ["page", "limit", "db"],
    "create_reservation": ["reservation_data", "db"],
    "get_reservation": ["reservation_id", "db"],
    "cancel_reservation": ["reservation_id", "db"],
    "check_book_reserved_by_another_member": ["book_id", "member_id", "db"],
}

RESERVATIONS_REQUIRES = {
    "Books": ["get_book_by_id(book_id, db)"],
    "Members": [
        "get_member_by_id(member_id, db)",
        "check_member_active(member_id, db)",
    ],
}