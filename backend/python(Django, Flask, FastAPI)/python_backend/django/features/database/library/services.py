from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from .models import Book, Fine, Loan, Member, Payment

DEFAULT_LOAN_DAYS = 14


class LibraryError(Exception):
    """Base class. API layer maps .code / .message to the standard error payload."""
    code = "library_error"
    message = "Library error"

    def __init__(self, message=None):
        super().__init__(message or self.message)
        self.message = message or self.message


class MemberNotActive(LibraryError):
    code = "member_not_active"
    message = "Member is not active."


class NoCopiesAvailable(LibraryError):
    code = "no_copies_available"
    message = "No copies of this book are available."


class AlreadyBorrowed(LibraryError):
    code = "already_borrowed"
    message = "Member already has this book on loan."


class LoanAlreadyReturned(LibraryError):
    code = "loan_already_returned"
    message = "This loan has already been returned."


@transaction.atomic
def borrow_book(*, book_id, member_id, days=DEFAULT_LOAN_DAYS) -> Loan:
    book = Book.objects.select_for_update().get(pk=book_id)  # lock the row
    member = Member.objects.get(pk=member_id)

    if member.status != Member.Status.ACTIVE:
        raise MemberNotActive()
    if book.available_copies < 1:
        raise NoCopiesAvailable()
    if Loan.objects.filter(book=book, member=member, returned_at__isnull=True).exists():
        raise AlreadyBorrowed()

    now = timezone.now()
    loan = Loan.objects.create(book=book, member=member, borrowed_at=now, due_date=now + timedelta(days=days))
    book.available_copies -= 1
    book.save(update_fields=["available_copies", "updated_at"])
    return loan


@transaction.atomic
def return_book(*, loan_id) -> Loan:
    loan = Loan.objects.select_for_update().get(pk=loan_id)
    if loan.returned_at is not None:
        raise LoanAlreadyReturned()

    book = Book.objects.select_for_update().get(pk=loan.book_id)
    loan.returned_at = timezone.now()
    loan.status = Loan.Status.RETURNED
    loan.save(update_fields=["returned_at", "status", "updated_at"])

    book.available_copies += 1
    book.save(update_fields=["available_copies", "updated_at"])
    return loan


@transaction.atomic
def apply_mpesa_callback(*, checkout_request_id, result_code, result_desc="",
                         receipt_number="", raw_callback=None) -> Payment:
    """
    Called by the M-Pesa webhook. Safe to call twice (Safaricom retries):
    a payment that is no longer PENDING is returned untouched.
    """
    payment = Payment.objects.select_for_update().get(checkout_request_id=checkout_request_id)
    if payment.status != Payment.Status.PENDING:
        return payment

    payment.result_code = result_code
    payment.result_desc = result_desc
    payment.raw_callback = raw_callback

    if result_code == 0:
        payment.status = Payment.Status.SUCCESS
        payment.mpesa_receipt_number = receipt_number
        payment.save()

        fine = Fine.objects.select_for_update().get(pk=payment.fine_id)
        fine.amount_paid = min(fine.amount, fine.amount_paid + Decimal(payment.amount))
        if fine.amount_paid >= fine.amount:
            fine.status = Fine.Status.PAID
            fine.paid_at = timezone.now()
        else:
            fine.status = Fine.Status.PARTIAL
        fine.save()
    else:
        payment.status = Payment.Status.CANCELLED if result_code == 1032 else Payment.Status.FAILED
        payment.save()
    return payment


# --------------------------------------------------------------------------- #
# Extra helpers other features call (see interface.py)
# --------------------------------------------------------------------------- #
class InvalidPaymentAmount(LibraryError):
    code = "invalid_payment_amount"
    message = "Payment amount must be greater than 0 and not more than the fine balance."


@transaction.atomic
def create_payment(*, fine_id, phone_number, amount) -> Payment:
    """Record a pending STK Push attempt (call BEFORE calling Daraja)."""
    fine = Fine.objects.select_for_update().get(pk=fine_id)
    amount = Decimal(amount)
    if amount <= 0 or amount > fine.balance:
        raise InvalidPaymentAmount()
    return Payment.objects.create(fine=fine, phone_number=phone_number, amount=amount)


def set_payment_checkout_ids(*, payment_id, merchant_request_id, checkout_request_id) -> Payment:
    """Store the ids Daraja returns, so the callback can find the payment."""
    payment = Payment.objects.get(pk=payment_id)
    payment.merchant_request_id = merchant_request_id
    payment.checkout_request_id = checkout_request_id
    payment.save(update_fields=["merchant_request_id", "checkout_request_id", "updated_at"])
    return payment


def mark_member_verified(*, member_id, registry_data, verified=True) -> Member:
    """Save the result of the student-registry check."""
    member = Member.objects.get(pk=member_id)
    member.is_verified = verified
    member.verified_at = timezone.now() if verified else None
    member.registry_data = registry_data
    member.save(update_fields=["is_verified", "verified_at", "registry_data", "updated_at"])
    return member


def mark_overdue_loans(*, now=None) -> int:
    """For the scheduled job: flips active loans past their due date to 'overdue'."""
    now = now or timezone.now()
    return Loan.objects.filter(
        status=Loan.Status.ACTIVE, returned_at__isnull=True, due_date__lt=now
    ).update(status=Loan.Status.OVERDUE, updated_at=now)


def record_notification(*, member_id, channel, kind, recipient, message, subject=""):
    """Create a 'queued' log row. The sender then calls mark_notification_sent/failed."""
    from .models import Notification
    return Notification.objects.create(
        member_id=member_id, channel=channel, kind=kind,
        recipient=recipient, subject=subject, message=message,
    )


def mark_notification_sent(*, notification_id, provider_response=""):
    from .models import Notification
    n = Notification.objects.get(pk=notification_id)
    n.status = Notification.Status.SENT
    n.sent_at = timezone.now()
    n.provider_response = provider_response
    n.save(update_fields=["status", "sent_at", "provider_response", "updated_at"])
    return n


def mark_notification_failed(*, notification_id, provider_response=""):
    from .models import Notification
    n = Notification.objects.get(pk=notification_id)
    n.status = Notification.Status.FAILED
    n.provider_response = provider_response
    n.save(update_fields=["status", "provider_response", "updated_at"])
    return n