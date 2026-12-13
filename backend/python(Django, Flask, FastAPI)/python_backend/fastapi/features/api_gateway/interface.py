
"""
API GATEWAY FEATURE INTERFACE

EXPOSES:
HTTP operations defined in the canonical OpenAPI specification.

REQUIRES:
Core Library and other feature services.

Books, Members and Loans currently use temporary mock storage.
"""

API_GATEWAY_EXPOSES = {
    "system": [
        "checkHealth",
    ],
    "authentication": [
        "login",
    ],
    "books": [
        "listBooks",
        "createBook",
        "getBook",
        "replaceBook",
        "updateBook",
        "deleteBook",
    ],
    "members": [
        "listMembers",
        "registerMember",
        "getMember",
        "updateMember",
        "deactivateMember",
    ],
    "loans": [
        "listLoans",
        "borrowBook",
        "getLoan",
        "returnLoan",
        "renewLoan",
    ],
    "reservations": [
        "listReservations",
        "createReservation",
        "getReservation",
        "cancelReservation",
    ],
    "fines": [
        "listFines",
        "getFine",
        "calculateFine",
        "payFine",
    ],
    "categories": [
        "listCategories",
        "createCategory",
        "getCategory",
    ],
    "authors": [
        "listAuthors",
        "createAuthor",
        "getAuthor",
    ],
    "notifications": [
        "listNotifications",
        "sendNotification",
        "sendEmailNotification",
        "sendSmsNotification",
    ],
    "external": [
        "lookupBookByIsbn",
        "verifyStudentEnrollment",
    ],
    "payments": [
        "initiateMpesaPayment",
    ],
    "ai": [
        "getBookRecommendations",
        "searchBooks",
        "forecastBookDemand",
        "suggestBookCategories",
        "chatWithLibraryAssistant",
    ],
}

API_GATEWAY_REQUIRES = {
    "CoreLibrary": [
        "get_books",
        "create_book",
        "get_book",
        "update_book",
        "patch_book",
        "delete_book",
        "get_members",
        "register_member",
        "get_member",
        "update_member",
        "deactivate_member",
        "get_loans",
        "create_loan",
        "get_loan",
        "return_loan",
        "renew_loan",
        "get_reservations",
        "create_reservation",
        "get_reservation",
        "cancel_reservation",
    ],
    "Database": [
        "get_db",
        "check_database_connection",
        "create_tables",
    ],
    "Storage": [
        "temporary in-memory mock storage",
    ],
}