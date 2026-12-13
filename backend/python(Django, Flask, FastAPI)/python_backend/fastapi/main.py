
from fastapi import FastAPI

from features.api_gateway import (
    books_router,
    members_router,
    loans_router,
)


app = FastAPI(
    title="Kisii University Library API",
    version="1.0.0",
)


app.include_router(books_router, prefix="/v1")
app.include_router(members_router, prefix="/v1")
app.include_router(loans_router, prefix="/v1")


@app.get("/v1/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "storage": "temporary mock data",
    }
