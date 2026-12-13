from decimal import Decimal
from datetime import timedelta

import pytest
from django.utils import timezone

from library import interface, services
from library.models import Book, Fine, Loan, Member, Notification, Payment


@pytest.fixture
def member(db):
    return Member.objects.create(reg_no="R1", first_name="A", last_name="B", email="a@x.com")


def test_payment_flow_via_interface(member):
    fine = Fine.objects.create(member=member, amount=Decimal("200.00"))
    p = interface.create_payment(fine_id=fine.id, phone_number="254700000000", amount="150")
    interface.set_payment_checkout_ids(payment_id=p.id, merchant_request_id="m1", checkout_request_id="c1")
    interface.apply_mpesa_callback(checkout_request_id="c1", result_code=0, receipt_number="X1")
    fine.refresh_from_db()
    assert fine.status == Fine.Status.PARTIAL and fine.amount_paid == Decimal("150.00")


def test_payment_more_than_balance_rejected(member):
    fine = Fine.objects.create(member=member, amount=Decimal("50.00"))
    with pytest.raises(services.InvalidPaymentAmount):
        interface.create_payment(fine_id=fine.id, phone_number="254700000000", amount="60")


def test_mark_overdue_loans(member):
    book = Book.objects.create(isbn="9", title="T", total_copies=1, available_copies=0)
    past = timezone.now() - timedelta(days=20)
    Loan.objects.create(book=book, member=member, borrowed_at=past, due_date=past + timedelta(days=14))
    assert interface.mark_overdue_loans() == 1
    assert Loan.objects.get().status == Loan.Status.OVERDUE


def test_mark_member_verified(member):
    interface.mark_member_verified(member_id=member.id, registry_data={"course": "IT"})
    member.refresh_from_db()
    assert member.is_verified and member.registry_data == {"course": "IT"}


def test_notification_log(member):
    n = interface.record_notification(member_id=member.id, channel="sms", kind="overdue_alert",
                                      recipient="254700000000", message="Overdue")
    interface.mark_notification_sent(notification_id=n.id, provider_response="ok")
    n.refresh_from_db()
    assert n.status == Notification.Status.SENT and n.sent_at is not None
