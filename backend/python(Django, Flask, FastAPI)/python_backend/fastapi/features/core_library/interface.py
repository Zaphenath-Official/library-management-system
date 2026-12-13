
"""
CORE LIBRARY FEATURE INTERFACE

EXPOSES:
Functions provided by the Core Library feature.

REQUIRES:
Functions needed from other features.

Books, Members and Loans currently use temporary in-memory
mock storage. Database integration will replace this later.
"""

# BOOKS
BOOKS_EXPOSES = {
    "get_books": ["q", "category_id", "page", "limit", "sort"],
    "create_book": ["book_data"],
    "get_book": ["book_id"],
    "update_book": ["book_id", "book_data"],
    "patch_book": ["book_id", "book_data"],
    "delete_book": ["book_id"],
    "get_book_by_id": ["book_id"],
    "decrease_available_copies": ["book_id", "quantity"],
    "increase_available_copies": ["book_id", "quantity"],
}

BOOKS_REQUIRES = {}

# MEMBERS
MEMBERS_EXPOSES = {
    "get_members": ["page", "limit"],
    "get_member": ["member_id"],
    "register_member": ["member_data"],
    "update_member": ["member_id", "member_data"],
    "deactivate_member": ["member_id"],
    "get_member_by_id": ["member_id"],
    "check_member_active": ["member_id"],
}

MEMBERS_REQUIRES = {}

# LOANS
LOANS_EXPOSES = {
    "get_loans": ["member_id", "status", "page", "limit"],
    "create_loan": ["loan_data"],
    "get_loan": ["loan_id"],
    "return_loan": ["loan_id", "background_tasks"],
    "renew_loan": ["loan_id"],
    "get_loan_by_id": ["loan_id"],
}
LOANS_REQUIRES = {
    "Books": [
        "get_book_by_id(book_id)",
        "decrease_available_copies(book_id, quantity)",
        "increase_available_copies(book_id, quantity)",
    ],
    "Members": [
        "get_member_by_id(member_id)",
        "check_member_active(member_id)",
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
    "check_book_reserved_by_another_member": [
        "book_id", "member_id", "db"
    ],
}

RESERVATIONS_REQUIRES = {
    "Books": ["get_book_by_id(book_id, db)"],
    "Members": [
        "get_member_by_id(member_id, db)",
        "check_member_active(member_id, db)",
    ],
}
