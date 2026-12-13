"""
interface.py - Feature 4: Database Integration & Persistence  (Daniel Munywoki)

Used at merge time. Read this file to connect features:
  PART A = functions I PROVIDE (other features call these)
  PART B = functions I EXPECT from other features (their owners implement them)

The real URLs / JSON shapes follow the OpenAPI spec; this file only describes
how the Python code of the features connects.
"""

# =========================================================================== #
# PART A - PROVIDED BY ME (implemented in library/services.py and models.py)
# =========================================================================== #
from library.services import (  # noqa: F401
    # --- Core Library Domain (Alphonce Ouma) ---------------------------------
    borrow_book,             # (*, book_id, member_id, days=14) -> Loan
    return_book,             # (*, loan_id) -> Loan
    # --- Payments (Ishmael Mogwasi) ------------------------------------------
    create_payment,          # (*, fine_id, phone_number, amount) -> Payment   [call before Daraja]
    set_payment_checkout_ids,  # (*, payment_id, merchant_request_id, checkout_request_id) -> Payment
    apply_mpesa_callback,    # (*, checkout_request_id, result_code, result_desc="",
                             #     receipt_number="", raw_callback=None) -> Payment  [webhook]
    # --- External integrations (Ocholla James) -------------------------------
    mark_member_verified,    # (*, member_id, registry_data: dict, verified=True) -> Member
    # --- Notifications (Gideon Koech) ----------------------------------------
    record_notification,     # (*, member_id, channel, kind, recipient, message, subject="") -> Notification
    mark_notification_sent,  # (*, notification_id, provider_response="") -> Notification
    mark_notification_failed,  # (*, notification_id, provider_response="") -> Notification
    # --- Background jobs (Alphonce Okwach) -----------------------------------
    mark_overdue_loans,      # (*, now=None) -> int  (number of loans flipped to overdue)
    # --- Errors (Brian Atambo maps these to the standard error payload) ------
    LibraryError,            # base; has .code and .message
    MemberNotActive, NoCopiesAvailable, AlreadyBorrowed,
    LoanAlreadyReturned, InvalidPaymentAmount,
)
from library.models import (  # noqa: F401   models everyone can import
    Author, Category, Book, Member, Loan, Reservation, Fine, Payment, Notification,
)
from library import serializers  # noqa: F401   (BookSerializer, MemberSerializer, LoanSerializer, ...)


# =========================================================================== #
# PART B - EXPECTED FROM OTHER FEATURES (stubs: owners implement these)
# My code does not call them yet; whoever merges wires them where noted.
# =========================================================================== #

# --- From Authentication (Jayson Okerosi) ----------------------------------
# Not a function: I need settings.AUTH_USER_MODEL to point to the project's user
# model (Member.user is a OneToOneField to it). Default django User is fine.

# --- From Notifications (Gideon Koech) -------------------------------------
def send_payment_receipt(member_id, receipt_number, amount):
    """Send an SMS/email receipt. WIRE: call after apply_mpesa_callback() returns
    a Payment with status 'success'."""
    raise NotImplementedError("Owner: Gideon Koech")


def send_reservation_ready_notice(member_id, book_id):
    """WIRE: call after return_book() when the next reservation becomes 'ready'."""
    raise NotImplementedError("Owner: Gideon Koech")


# --- From Core Library Domain (Alphonce Ouma) ------------------------------
def calculate_fine_amount(loan_id):
    """Return Decimal fine for an overdue loan. WIRE: Fine rows are created with this amount."""
    raise NotImplementedError("Owner: Alphonce Ouma")


def promote_next_reservation(book_id):
    """Mark the first 'pending' reservation of this book as 'ready'. WIRE: after return_book()."""
    raise NotImplementedError("Owner: Alphonce Ouma")


# --- From External Integrations (Ocholla James) ----------------------------
def verify_student(reg_no):
    """Return dict {'verified': bool, ...registry fields}. WIRE: result goes to mark_member_verified()."""
    raise NotImplementedError("Owner: Ocholla James")
