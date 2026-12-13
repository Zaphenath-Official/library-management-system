
from datetime import date

from pydantic import BaseModel, Field

from features.api_gateway.schemas.books import BookResponse


class DemandForecastResponse(BaseModel):
    book_id: int = Field(alias="bookId")
    forecast_period: date = Field(alias="forecastPeriod")
    estimated_loans: float = Field(alias="estimatedLoans", ge=0)
    confidence: float | None = Field(default=None, ge=0, le=1)

    model_config = {"populate_by_name": True}


class CategorizeRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    publisher: str | None = None
    author_names: list[str] = Field(
        default_factory=list,
        alias="authorNames",
    )

    model_config = {"populate_by_name": True}


class CategorySuggestion(BaseModel):
    category_id: int = Field(alias="categoryId")
    name: str | None = None
    confidence: float = Field(ge=0, le=1)

    model_config = {"populate_by_name": True}


class CategorizeResponse(BaseModel):
    suggestions: list[CategorySuggestion]


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: str | None = Field(
        default=None,
        alias="conversationId",
        max_length=100,
    )

    model_config = {"populate_by_name": True}


class ChatResponse(BaseModel):
    message: str
    conversation_id: str | None = Field(
        default=None,
        alias="conversationId",
    )
    sources: list[str] = Field(default_factory=list)

    model_config = {"populate_by_name": True}


class BookSearchResponse(BaseModel):
    books: list[BookResponse]
