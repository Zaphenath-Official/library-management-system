
from collections import Counter
from datetime import date, datetime, timedelta
import re
from uuid import uuid4

from features.mock_data.repository import books, loans, members


# Demonstration categories only. These IDs are placeholders until
# the actual category service is provided by the team.
MOCK_CATEGORIES = {
    1: ("Computer Science", ["programming", "python", "software", "coding", "computer"]),
    2: ("Fiction", ["novel", "fiction", "story", "adventure"]),
    3: ("Science", ["science", "physics", "chemistry", "biology"]),
    4: ("Business", ["business", "management", "finance", "economics"]),
    5: ("Education", ["learning", "education", "teaching", "study"]),
}

STOP_WORDS = {
    "a", "an", "the", "and", "or", "for", "to", "of", "in",
    "about", "with", "on", "by", "books", "book", "please",
    "find", "show", "me", "some",
}


def _book_text(book: dict) -> str:
    return " ".join(
        str(book.get(field) or "")
        for field in ("title", "description", "publisher", "isbn")
    ).lower()


async def get_book_recommendations(member_id: int):
    member = members.get(member_id)

    if member is None:
        return None

    borrowed_book_ids = {
        loan["book_id"]
        for loan in loans.values()
        if loan["member_id"] == member_id
    }

    borrowed_categories = Counter(
        books[book_id].get("category_id")
        for book_id in borrowed_book_ids
        if book_id in books and books[book_id].get("category_id") is not None
    )

    candidates = [
        book for book in books.values()
        if book["id"] not in borrowed_book_ids
    ]

    candidates.sort(
        key=lambda book: (
            borrowed_categories.get(book.get("category_id"), 0),
            book.get("available_copies", 0),
        ),
        reverse=True,
    )

    return candidates[:10]


async def search_books(query: str):
    words = [
        word for word in re.findall(r"[a-zA-Z0-9]+", query.lower())
        if word not in STOP_WORDS
    ]

    if not words:
        return []

    scored = []

    for book in books.values():
        text = _book_text(book)
        score = sum(text.count(word) for word in words)

        if score:
            scored.append((score, book))

    scored.sort(
        key=lambda item: (item[0], item[1]["title"].lower()),
        reverse=True,
    )

    return [book for _, book in scored[:20]]


async def forecast_book_demand(
    category_id: int | None = None,
    horizon_days: int = 30,
):
    today = date.today()
    cutoff = datetime.now() - timedelta(days=90)

    loan_counts = Counter()

    for loan in loans.values():
        borrowed_at = loan.get("borrowed_at")

        if borrowed_at is None:
            continue

        if borrowed_at >= cutoff:
            loan_counts[loan["book_id"]] += 1

    forecasts = []

    for book in books.values():
        if category_id is not None and book.get("category_id") != category_id:
            continue

        observed_loans = loan_counts.get(book["id"], 0)
        estimate = round(observed_loans * horizon_days / 90, 2)

        forecasts.append({
            "bookId": book["id"],
            "forecastPeriod": (today + timedelta(days=horizon_days)).isoformat(),
            "estimatedLoans": estimate,
            "confidence": 0.3 if observed_loans else 0.1,
        })

    forecasts.sort(
        key=lambda item: item["estimatedLoans"],
        reverse=True,
    )

    return forecasts


async def suggest_book_categories(book_data: dict):
    text = " ".join([
        book_data.get("title", ""),
        book_data.get("description") or "",
        book_data.get("publisher") or "",
        " ".join(book_data.get("author_names", [])),
    ]).lower()

    suggestions = []

    for category_id, (name, keywords) in MOCK_CATEGORIES.items():
        matches = sum(
            1 for keyword in keywords
            if keyword in text
        )

        if matches:
            suggestions.append({
                "categoryId": category_id,
                "name": name,
                "confidence": min(0.5 + matches * 0.1, 0.95),
            })

    suggestions.sort(
        key=lambda item: item["confidence"],
        reverse=True,
    )

    return {"suggestions": suggestions[:3]}


async def chat_with_library_assistant(
    message: str,
    conversation_id: str | None = None,
):
    question = message.lower()

    if any(word in question for word in ["borrow", "loan", "borrowing"]):
        answer = (
            "The standard borrowing period in this demonstration system "
            "is 14 days. You may renew an eligible active loan once for "
            "an additional 7 days."
        )
        sources = ["Library loan policy"]

    elif any(word in question for word in ["renew", "extension"]):
        answer = (
            "An active loan can be renewed once for an additional "
            "7 days, provided it is not overdue."
        )
        sources = ["Library loan policy"]

    elif any(word in question for word in ["search", "find", "book", "isbn"]):
        answer = (
            "You can search the library catalogue using a book title, "
            "ISBN, or relevant words through the library search feature."
        )
        sources = ["Library catalogue"]

    elif any(word in question for word in ["payment", "mpesa", "fine"]):
        answer = (
            "The demonstration system supports mock M-Pesa payment "
            "initiation for fines. This assistant does not initiate "
            "payments or process financial transactions."
        )
        sources = ["Library payment information"]

    else:
        answer = (
            "I can help with borrowing periods, loan renewals, "
            "book searches, and general library information. "
            "Please ask about one of these topics."
        )
        sources = ["Library support information"]

    return {
        "message": answer,
        "conversationId": conversation_id or str(uuid4()),
        "sources": sources,
    }
