
from fastapi import APIRouter, Depends, HTTPException, Query

from features.api_gateway.dependencies import (
    get_current_user,
    require_roles,
)
from features.api_gateway.schemas.ai import (
    DemandForecastResponse,
    CategorizeRequest,
    CategorizeResponse,
    ChatRequest,
    ChatResponse,
)
from features.api_gateway.schemas.books import BookResponse
from features.ai_features.service import (
    get_book_recommendations,
    search_books,
    forecast_book_demand,
    suggest_book_categories,
    chat_with_library_assistant,
)


router = APIRouter(
    prefix="/ai",
    tags=["AI"],
    dependencies=[Depends(get_current_user)],
)


@router.get(
    "/recommendations/{memberId}",
    response_model=list[BookResponse],
    operation_id="getBookRecommendations",
)
async def book_recommendations(
    memberId: int,
    current_user: dict = Depends(get_current_user),
):
    if (
        current_user["memberId"] != memberId
        and current_user["role"] != "librarian"
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only view your own recommendations",
        )

    recommendations = await get_book_recommendations(memberId)

    if recommendations is None:
        raise HTTPException(
            status_code=404,
            detail="Member not found",
        )

    return recommendations


@router.get(
    "/search",
    response_model=list[BookResponse],
    operation_id="searchBooks",
)
async def natural_language_search(
    q: str = Query(..., min_length=1),
):
    return await search_books(q)


@router.get(
    "/forecast/demand",
    response_model=list[DemandForecastResponse],
    operation_id="forecastBookDemand",
)
async def demand_forecast(
    category_id: int | None = Query(default=None, alias="categoryId", ge=1),
    horizon_days: int = Query(default=30, alias="horizonDays", ge=1, le=365),
    current_user: dict = Depends(require_roles("librarian")),
):
    return await forecast_book_demand(category_id, horizon_days)


@router.post(
    "/categorize",
    response_model=CategorizeResponse,
    operation_id="suggestBookCategories",
)
async def categorize_book(
    request: CategorizeRequest,
    current_user: dict = Depends(require_roles("librarian")),
):
    return await suggest_book_categories(
        request.model_dump(
            by_alias=False,
            exclude_none=True,
        )
    )


@router.post(
    "/chat",
    response_model=ChatResponse,
    operation_id="chatWithLibraryAssistant",
)
async def library_chat(
    request: ChatRequest,
):
    return await chat_with_library_assistant(
        request.message,
        request.conversation_id,
    )
