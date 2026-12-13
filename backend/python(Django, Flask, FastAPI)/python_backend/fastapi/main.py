
from fastapi import FastAPI

from features.api_gateway import (
    books_router,
    members_router,
    loans_router,
    auth_router,
    payments_router,
    external_router,
    ai_router,
    notifications_router,
)

app = FastAPI(
    title="Kisii University Library API",
    version="1.0.0",
)

app.include_router(auth_router, prefix="/v1")
app.include_router(books_router, prefix="/v1")
app.include_router(members_router, prefix="/v1")
app.include_router(loans_router, prefix="/v1")
app.include_router(payments_router, prefix="/v1")
app.include_router(external_router, prefix="/v1")
app.include_router(ai_router, prefix="/v1")
app.include_router(notifications_router, prefix="/v1")


@app.get("/v1/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "storage": "temporary mock data",
    }
