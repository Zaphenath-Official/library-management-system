
"""
AI FEATURES INTERFACE

EXPOSES:
- get_book_recommendations
- search_books
- forecast_book_demand
- suggest_book_categories
- chat_with_library_assistant

REQUIRES:
- Temporary mock books, members and loans repositories

NOTES:
- AI operations currently use deterministic mock logic.
- Demand forecasts are estimates based on available loan history.
- Category suggestions use temporary demonstration categories.
- Recommendations do not modify borrowing records.
- Chat does not initiate payments or modify accounts.
- No external AI provider is contacted.
"""

AI_FEATURES_EXPOSES = [
    "get_book_recommendations",
    "search_books",
    "forecast_book_demand",
    "suggest_book_categories",
    "chat_with_library_assistant",
]

AI_FEATURES_REQUIRES = [
    "books",
    "members",
    "loans",
]
