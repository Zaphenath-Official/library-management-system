import uuid

from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class TimeStampedModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


# Catalog

class Author(TimeStampedModel):
    name = models.CharField(max_length=255)
    biography = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["name"], name="author_name_idx")]

    def __str__(self):
        return self.name


class Category(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Book(TimeStampedModel):
    isbn = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    publisher = models.CharField(max_length=255, blank=True)
    published_year = models.PositiveSmallIntegerField(null=True, blank=True)
    language = models.CharField(max_length=10, default="en")
    cover_url = models.URLField(blank=True)
    authors = models.ManyToManyField(Author, related_name="books", blank=True)
    category = models.ForeignKey(
        Category, null=True, blank=True, on_delete=models.SET_NULL, related_name="books"
    )
    total_copies = models.PositiveIntegerField(default=1)
    # Only change this through library.services (borrow/return) - never by hand.
    available_copies = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["title"]
        indexes = [
            models.Index(fields=["title"], name="book_title_idx"),
            models.Index(fields=["category", "title"], name="book_category_title_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(available_copies__lte=F("total_copies")),
                name="book_available_lte_total",
            ),
        ]

    def __str__(self):
        return f"{self.title} ({self.isbn})"

# Members

class Member(TimeStampedModel):
    class MemberType(models.TextChoices):
        STUDENT = "student", "Student"
        STAFF = "staff", "Staff"

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        SUSPENDED = "suspended", "Suspended"

    # Login account (owned by the Auth developer). Nullable so members can exist first.
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="member",
    )
    reg_no = models.CharField(max_length=30, unique=True)  # e.g. IN13/00024/24
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    member_type = models.CharField(max_length=10, choices=MemberType.choices, default=MemberType.STUDENT)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    # Filled by the student-registry integration (/external/students/{regNo}/verify)
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    registry_data = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        indexes = [
            models.Index(fields=["status"], name="member_status_idx"),
            models.Index(fields=["last_name", "first_name"], name="member_name_idx"),
        ]

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self):
        return f"{self.reg_no} - {self.full_name}"

# Circulation

class Loan(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        OVERDUE = "overdue", "Overdue"
        RETURNED = "returned", "Returned"

    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="loans")
    member = models.ForeignKey(Member, on_delete=models.PROTECT, related_name="loans")
    borrowed_at = models.DateTimeField(default=timezone.now)
    due_date = models.DateTimeField()
    returned_at = models.DateTimeField(null=True, blank=True)
    renewal_count = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)

    class Meta:
        ordering = ["-borrowed_at"]
        indexes = [
            models.Index(fields=["member", "status"], name="loan_member_status_idx"),
            models.Index(fields=["status", "due_date"], name="loan_status_due_idx"),
            models.Index(fields=["book", "status"], name="loan_book_status_idx"),
        ]
        constraints = [
            # A member cannot hold the same book twice at the same time.
            models.UniqueConstraint(
                fields=["book", "member"],
                condition=Q(returned_at__isnull=True),
                name="uniq_open_loan_per_book_member",
            ),
            models.CheckConstraint(
                condition=Q(due_date__gte=F("borrowed_at")), name="loan_due_after_borrowed"
            ),
        ]

    def __str__(self):
        return f"Loan {self.id} ({self.status})"


class Reservation(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"      # waiting in the queue
        READY = "ready", "Ready for pickup"
        FULFILLED = "fulfilled", "Fulfilled"
        CANCELLED = "cancelled", "Cancelled"
        EXPIRED = "expired", "Expired"

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="reservations")
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="reservations")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        # Queue position = order of created_at among pending reservations of a book.
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["book", "status", "created_at"], name="resv_queue_idx"),
            models.Index(fields=["member", "status"], name="resv_member_status_idx"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["book", "member"],
                condition=Q(status__in=["pending", "ready"]),
                name="uniq_open_reservation_per_book_member",
            ),
        ]


# Money

class Fine(TimeStampedModel):
    class Reason(models.TextChoices):
        OVERDUE = "overdue", "Overdue"
        DAMAGE = "damage", "Damage"
        LOST = "lost", "Lost book"

    class Status(models.TextChoices):
        UNPAID = "unpaid", "Unpaid"
        PARTIAL = "partial", "Partially paid"
        PAID = "paid", "Paid"
        WAIVED = "waived", "Waived"

    member = models.ForeignKey(Member, on_delete=models.PROTECT, related_name="fines")
    loan = models.ForeignKey(Loan, null=True, blank=True, on_delete=models.SET_NULL, related_name="fines")
    reason = models.CharField(max_length=10, choices=Reason.choices, default=Reason.OVERDUE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)  # KES
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.UNPAID)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["member", "status"], name="fine_member_status_idx")]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gte=0), name="fine_amount_non_negative"),
            models.CheckConstraint(
                condition=Q(amount_paid__gte=0) & Q(amount_paid__lte=F("amount")),
                name="fine_paid_within_amount",
            ),
        ]

    @property
    def balance(self):
        return self.amount - self.amount_paid


class Payment(TimeStampedModel):
    """One M-Pesa STK Push attempt against a fine."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    fine = models.ForeignKey(Fine, on_delete=models.PROTECT, related_name="payments")
    phone_number = models.CharField(max_length=15)  # 2547XXXXXXXX
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    merchant_request_id = models.CharField(max_length=100, blank=True)
    checkout_request_id = models.CharField(max_length=100, null=True, blank=True, unique=True)
    mpesa_receipt_number = models.CharField(max_length=30, blank=True)
    result_code = models.IntegerField(null=True, blank=True)
    result_desc = models.CharField(max_length=255, blank=True)
    raw_callback = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status"], name="payment_status_idx")]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="payment_amount_positive"),
        ]

# Notifications

class Notification(TimeStampedModel):
    class Channel(models.TextChoices):
        EMAIL = "email", "Email"
        SMS = "sms", "SMS"

    class Kind(models.TextChoices):
        DUE_REMINDER = "due_reminder", "Due reminder"
        OVERDUE_ALERT = "overdue_alert", "Overdue alert"
        PICKUP_NOTICE = "pickup_notice", "Pickup notice"
        PAYMENT_RECEIPT = "payment_receipt", "Payment receipt"
        GENERAL = "general", "General"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name="notifications")
    channel = models.CharField(max_length=5, choices=Channel.choices)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.GENERAL)
    recipient = models.CharField(max_length=255)  # email address or phone number
    subject = models.CharField(max_length=255, blank=True)
    message = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)
    provider_response = models.TextField(blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["member", "-created_at"], name="notif_member_idx"),
            models.Index(fields=["status"], name="notif_status_idx"),
        ]
