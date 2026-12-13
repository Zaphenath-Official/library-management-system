from decimal import Decimal

import pytest
from django.db import IntegrityError, transaction

from library import services
from library.models import Book, Fine, Member, Payment


@pytest.fixture
def member(db):
    return Member.objects.create(reg_no="IN13/00024/24", first_name="Daniel", last_name="M", email="d@x.com")


@pytest.fixture
def book(db):
    return Book.objects.create(isbn="111", title="Algorithms", total_copies=1, available_copies=1)


def test_borrow_decrements_and_return_restores(member, book):
    loan = services.borrow_book(book_id=book.id, member_id=member.id)
    book.refresh_from_db()
    assert book.available_copies == 0
    services.return_book(loan_id=loan.id)
    book.refresh_from_db()
    assert book.available_copies == 1


def test_cannot_borrow_when_no_copies(member, book):
    other = Member.objects.create(reg_no="R2", first_name="A", last_name="B", email="b@x.com")
    services.borrow_book(book_id=book.id, member_id=member.id)
    with pytest.raises(services.NoCopiesAvailable):
        services.borrow_book(book_id=book.id, member_id=other.id)


def test_inactive_member_cannot_borrow(member, book):
    member.status = Member.Status.SUSPENDED
    member.save()
    with pytest.raises(services.MemberNotActive):
        services.borrow_book(book_id=book.id, member_id=member.id)


def test_double_return_rejected(member, book):
    loan = services.borrow_book(book_id=book.id, member_id=member.id)
    services.return_book(loan_id=loan.id)
    with pytest.raises(services.LoanAlreadyReturned):
        services.return_book(loan_id=loan.id)


def test_db_blocks_available_above_total(book):
    with pytest.raises(IntegrityError), transaction.atomic():
        Book.objects.filter(pk=book.pk).update(available_copies=5)


def test_mpesa_callback_is_idempotent(member):
    fine = Fine.objects.create(member=member, amount=Decimal("100.00"))
    Payment.objects.create(fine=fine, phone_number="254700000000", amount=Decimal("100.00"),
                           checkout_request_id="ws_CO_1")
    for _ in range(2):  # Safaricom may retry the webhook
        services.apply_mpesa_callback(checkout_request_id="ws_CO_1", result_code=0, receipt_number="ABC123")
    fine.refresh_from_db()
    assert fine.amount_paid == Decimal("100.00")
    assert fine.status == Fine.Status.PAID
