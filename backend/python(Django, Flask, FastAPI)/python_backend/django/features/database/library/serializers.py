from collections import OrderedDict

from rest_framework import serializers

from .models import Author, Book, Category, Fine, Loan, Member, Notification, Payment, Reservation

CAMELIZE = True


def to_camel(name: str) -> str:
    head, *rest = name.split("_")
    return head + "".join(p.title() for p in rest)


class ApiModelSerializer(serializers.ModelSerializer):
    """Base class: exposes fields in the casing the contract expects."""

    def get_fields(self):
        fields = super().get_fields()
        if not CAMELIZE:
            return fields
        out = OrderedDict()
        for name, field in fields.items():
            camel = to_camel(name)
            if camel != name and field.source is None:
                field.source = name
            out[camel] = field
        return out


class AuthorSerializer(ApiModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "name", "biography", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class CategorySerializer(ApiModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class BookSerializer(ApiModelSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    author_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Author.objects.all(), source="authors", write_only=True, required=False
    )
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category", allow_null=True, required=False
    )

    class Meta:
        model = Book
        fields = [
            "id", "isbn", "title", "description", "publisher", "published_year", "language",
            "cover_url", "authors", "author_ids", "category_id",
            "total_copies", "available_copies", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "available_copies", "created_at", "updated_at"]

    def create(self, validated_data):
        authors = validated_data.pop("authors", [])
        validated_data["available_copies"] = validated_data.get("total_copies", 1)
        book = Book.objects.create(**validated_data)
        book.authors.set(authors)
        return book

    def update(self, instance, validated_data):
        authors = validated_data.pop("authors", None)
        new_total = validated_data.get("total_copies")
        if new_total is not None:
            on_loan = instance.total_copies - instance.available_copies
            if new_total < on_loan:
                raise serializers.ValidationError(
                    {"totalCopies": f"Cannot be lower than copies currently on loan ({on_loan})."}
                )
            instance.available_copies = new_total - on_loan
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if authors is not None:
            instance.authors.set(authors)
        return instance


class MemberSerializer(ApiModelSerializer):
    class Meta:
        model = Member
        fields = [
            "id", "reg_no", "first_name", "last_name", "email", "phone", "member_type",
            "status", "is_verified", "verified_at", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "is_verified", "verified_at", "created_at", "updated_at"]


class LoanSerializer(ApiModelSerializer):
    book_id = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all(), source="book")
    member_id = serializers.PrimaryKeyRelatedField(queryset=Member.objects.all(), source="member")

    class Meta:
        model = Loan
        fields = [
            "id", "book_id", "member_id", "borrowed_at", "due_date", "returned_at",
            "renewal_count", "status",
        ]
        read_only_fields = ["id", "borrowed_at", "due_date", "returned_at", "renewal_count", "status"]


class ReservationSerializer(ApiModelSerializer):
    book_id = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all(), source="book")
    member_id = serializers.PrimaryKeyRelatedField(queryset=Member.objects.all(), source="member")
    queue_position = serializers.SerializerMethodField()

    class Meta:
        model = Reservation
        fields = ["id", "book_id", "member_id", "status", "queue_position", "expires_at", "created_at"]
        read_only_fields = ["id", "status", "expires_at", "created_at"]

    def get_queue_position(self, obj):
        if obj.status != Reservation.Status.PENDING:
            return None
        return Reservation.objects.filter(
            book_id=obj.book_id, status=Reservation.Status.PENDING, created_at__lte=obj.created_at
        ).count()


class FineSerializer(ApiModelSerializer):
    member_id = serializers.PrimaryKeyRelatedField(queryset=Member.objects.all(), source="member")
    loan_id = serializers.PrimaryKeyRelatedField(
        queryset=Loan.objects.all(), source="loan", allow_null=True, required=False
    )
    balance = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Fine
        fields = [
            "id", "member_id", "loan_id", "reason", "amount", "amount_paid", "balance",
            "status", "paid_at", "created_at",
        ]
        read_only_fields = ["id", "amount_paid", "status", "paid_at", "created_at"]


class PaymentSerializer(ApiModelSerializer):
    fine_id = serializers.PrimaryKeyRelatedField(queryset=Fine.objects.all(), source="fine")

    class Meta:
        model = Payment
        fields = [
            "id", "fine_id", "phone_number", "amount", "status", "checkout_request_id",
            "mpesa_receipt_number", "result_desc", "created_at",
        ]
        read_only_fields = [
            "id", "status", "checkout_request_id", "mpesa_receipt_number", "result_desc", "created_at",
        ]


class NotificationSerializer(ApiModelSerializer):
    member_id = serializers.PrimaryKeyRelatedField(queryset=Member.objects.all(), source="member")

    class Meta:
        model = Notification
        fields = [
            "id", "member_id", "channel", "kind", "recipient", "subject", "message",
            "status", "sent_at", "created_at",
        ]
        read_only_fields = ["id", "status", "sent_at", "created_at"]
